import json
import logging
from urllib.parse import quote_plus

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import AIQuestion, Category, UserActivity, UserAnswer, UserQuizAttempt
from .services.ai_questions import generate_questions
from .services.ai_utils import call_ai_explanation_api
from .services.scoring import answers_match, calculate_score

logger = logging.getLogger(__name__)


@login_required
def subcategory_selection(request, category_id):
    """
    Select subcategory, difficulty, and number of questions

    Args:
        request: HTTP request
        category_id: ID of the selected category
    """
    category = get_object_or_404(Category, pk=category_id)
    subcategories = category.subcategories.all()

    if request.method == "POST":
        subcategory_id = request.POST.get("subcategory")
        difficulty = request.POST.get("difficulty", "").capitalize()
        num_questions = request.POST.get("num_questions")

        if subcategory_id and difficulty and num_questions:
            try:
                if difficulty not in {"Easy", "Medium", "Hard"}:
                    raise ValueError("Choose a valid difficulty.")

                subcat = get_object_or_404(category.subcategories, pk=subcategory_id)
                num_questions = int(num_questions)

                if num_questions < 1 or num_questions > 50:
                    raise ValueError("Number of questions must be between 1 and 50")

                questions = generate_questions(
                    category.name,
                    subcat.name,
                    difficulty,
                    num_questions,
                )

                if not questions:
                    raise ValueError("No questions are available for this selection.")

                question_ids = []
                with transaction.atomic():
                    for question in questions[:num_questions]:
                        question_text = question.get("question")
                        options = question.get("options")
                        answer = question.get("answer")
                        if (
                            not isinstance(question_text, str)
                            or not question_text.strip()
                            or not isinstance(options, list)
                            or len(options) != 4
                            or not all(isinstance(option, str) for option in options)
                            or answer not in options
                        ):
                            continue

                        question_lookup = {
                            "category": category.name,
                            "subcategory": subcat.name,
                            "difficulty": difficulty,
                            "question_text": question_text.strip(),
                        }
                        try:
                            saved_question, _ = AIQuestion.objects.get_or_create(
                                **question_lookup,
                                defaults={"options": options, "answer": answer},
                            )
                        except AIQuestion.MultipleObjectsReturned:
                            saved_question = (
                                AIQuestion.objects.filter(**question_lookup).order_by("pk").first()
                            )
                            if saved_question is None:
                                raise
                            logger.warning(
                                "Duplicate AIQuestion rows found; reusing question %s",
                                saved_question.pk,
                            )
                        if saved_question.pk not in question_ids:
                            question_ids.append(saved_question.pk)

                if not question_ids:
                    raise ValueError("The question provider returned invalid question data.")
                if len(question_ids) < num_questions:
                    question_word = "question" if len(question_ids) == 1 else "questions"
                    verb = "is" if len(question_ids) == 1 else "are"
                    raise ValueError(
                        f"Only {len(question_ids)} unique {question_word} {verb} available for this "
                        f"selection; you requested {num_questions}. Choose a smaller count or "
                        "configure a question provider."
                    )

                # Store quiz metadata in session
                request.session["ai_category"] = category.name
                request.session["ai_subcategory"] = subcat.name
                request.session["ai_difficulty"] = difficulty
                request.session["ai_num_questions"] = num_questions
                request.session["pending_quiz_question_ids"] = question_ids

                return redirect("quiz_start")

            except Http404:
                raise
            except ValueError as exc:
                error = str(exc)
            except Exception:
                logger.exception("Question generation failed for category %s", category.pk)
                error = "Questions could not be prepared. Please try again."
        else:
            error = "Please select all options."

        return render(
            request,
            "quizzes/subcategory_selection.html",
            {
                "category": category,
                "subcategories": subcategories,
                "error": error,
            },
        )

    return render(
        request,
        "quizzes/subcategory_selection.html",
        {
            "category": category,
            "subcategories": subcategories,
        },
    )


@login_required
def quiz_start(request):
    """Load the selected questions and create or resume the user's attempt."""
    category = request.session.get("ai_category")
    subcategory = request.session.get("ai_subcategory")
    difficulty = request.session.get("ai_difficulty")
    try:
        requested_count = int(request.session.get("ai_num_questions", 0))
    except (TypeError, ValueError):
        requested_count = 0

    if not category or not subcategory or difficulty not in {"Easy", "Medium", "Hard"}:
        return redirect("categories")
    if requested_count < 1 or requested_count > 50:
        return redirect("categories")

    pending_ids = request.session.pop("pending_quiz_question_ids", [])
    if not isinstance(pending_ids, list):
        pending_ids = []

    questions_by_id = {}
    if pending_ids:
        questions_by_id = {
            question.pk: question
            for question in AIQuestion.objects.filter(
                pk__in=pending_ids,
                category=category,
                subcategory=subcategory,
                difficulty=difficulty,
            )
        }
        questions = [
            questions_by_id[question_id]
            for question_id in pending_ids
            if question_id in questions_by_id
        ]
    else:
        questions = list(
            AIQuestion.objects.filter(
                category=category,
                subcategory=subcategory,
                difficulty=difficulty,
            ).order_by("-created_at")[:requested_count]
        )

    if not questions:
        return redirect("categories")

    question_ids = [question.pk for question in questions]
    request.session["quiz_question_ids"] = question_ids

    attempt = None
    attempt_id = request.session.get("current_attempt_id")
    if attempt_id:
        attempt = UserQuizAttempt.objects.filter(
            pk=attempt_id,
            user=request.user,
            category=category,
            subcategory=subcategory,
            difficulty=difficulty,
            completed=False,
        ).first()

    if attempt is None:
        attempt = UserQuizAttempt.objects.create(
            user=request.user,
            category=category,
            subcategory=subcategory,
            difficulty=difficulty,
            started_at=timezone.now(),
        )
        request.session["current_attempt_id"] = attempt.pk

    seconds_per_question = {"Easy": 60, "Medium": 90, "Hard": 120}[difficulty]
    timer_seconds = len(question_ids) * seconds_per_question

    return render(
        request,
        "quizzes/quiz_start.html",
        {
            "questions": questions,
            "total_questions": len(question_ids),
            "category": category,
            "subcategory": subcategory,
            "difficulty": difficulty,
            "timer_seconds": timer_seconds,
            "timer_minutes": timer_seconds // 60,
            "attempt_id": attempt.pk,
        },
    )


@require_POST
@login_required
def quiz_submit(request):
    """Validate and save one submission for the user's active quiz attempt."""
    raw_attempt_id = request.session.get("current_attempt_id")
    raw_question_ids = request.session.get("quiz_question_ids", [])
    try:
        attempt_id = int(raw_attempt_id)
        question_ids = [int(question_id) for question_id in raw_question_ids]
    except (TypeError, ValueError):
        return redirect("categories")

    if not question_ids or len(question_ids) > 50 or len(set(question_ids)) != len(question_ids):
        return redirect("categories")

    attempt = UserQuizAttempt.objects.filter(pk=attempt_id, user=request.user).first()
    if attempt is None:
        return redirect("categories")
    if attempt.completed:
        return redirect("quiz_results")

    questions_by_id = {
        question.pk: question
        for question in AIQuestion.objects.filter(
            pk__in=question_ids,
            category=attempt.category,
            subcategory=attempt.subcategory,
            difficulty=attempt.difficulty,
        )
    }
    if len(questions_by_id) != len(question_ids):
        return HttpResponseBadRequest("Invalid quiz question list.")

    correct_count = 0
    answers_to_save = []
    session_answers = {}
    for question_id in question_ids:
        question = questions_by_id[question_id]
        submitted_answer = request.POST.get(f"question_{question_id}", "").strip()
        if not submitted_answer:
            continue

        options = question.options
        if not isinstance(options, list) or submitted_answer not in options:
            return HttpResponseBadRequest("Invalid answer choice.")

        is_correct = answers_match(submitted_answer, question.answer)
        if is_correct:
            correct_count += 1
            explanation = ""
            reference_link = ""
            learning_source = ""
        else:
            explanation = call_ai_explanation_api(
                question.question_text,
                question.answer,
                submitted_answer,
            )
            reference_link = f"https://www.google.com/search?q={quote_plus(question.question_text)}"
            learning_source = "Google Search"

        answers_to_save.append(
            {
                "question": question,
                "user_answer": submitted_answer,
                "is_correct": is_correct,
                "explanation": explanation,
                "reference_link": reference_link,
                "learning_source": learning_source,
            }
        )
        session_answers[str(question_id)] = submitted_answer

    score_percentage = calculate_score(correct_count, len(question_ids))
    with transaction.atomic():
        for answer_data in answers_to_save:
            question = answer_data.pop("question")
            UserAnswer.objects.update_or_create(
                attempt=attempt,
                question=question,
                defaults=answer_data,
            )

        attempt.score_percentage = score_percentage
        attempt.completed = True
        attempt.completed_at = timezone.now()
        attempt.save(update_fields=["score_percentage", "completed", "completed_at"])
        UserActivity.objects.create(
            user=request.user,
            activity_type="Quiz Completed",
            description=f"Completed quiz in {attempt.category} ({attempt.subcategory})",
        )

    request.session["quiz_answers"] = session_answers
    request.session["quiz_score"] = score_percentage
    logger.info("Quiz attempt %s completed with score %.1f%%", attempt.pk, score_percentage)
    return redirect("quiz_results")


@login_required
def quiz_results(request):
    """Display quiz results with explanations and feedback options"""
    attempt_id = request.session.get("current_attempt_id")
    if not attempt_id:
        return redirect("quiz_start")

    try:
        attempt = UserQuizAttempt.objects.get(id=attempt_id, user=request.user)
    except UserQuizAttempt.DoesNotExist:
        return redirect("quiz_start")

    # Pull the questions for THIS attempt from session
    question_ids = request.session.get("quiz_question_ids", [])

    total_questions = len(question_ids)

    if total_questions == 0:
        return redirect("quiz_start")

    # Optimize query with select_related and maintain question_ids sequence
    questions_map = {q.id: q for q in AIQuestion.objects.filter(id__in=question_ids)}
    answers_qs = attempt.answers.select_related("question")
    user_ans_dict = {ua.question_id: ua for ua in answers_qs}

    result_list = []
    correct_count = 0

    for qid in question_ids:
        q = questions_map.get(qid)
        if not q:
            continue
        ua = user_ans_dict.get(q.id)
        if ua:
            is_correct = ua.is_correct
            user_answer = ua.user_answer
            explanation = ua.explanation
        else:
            is_correct = False
            user_answer = None
            explanation = ""

        if is_correct:
            correct_count += 1

        result_list.append(
            {
                "question": q,
                "user_answer": user_answer,
                "is_correct": is_correct,
                "answer_id": ua.id if ua else None,
                "explanation": explanation,
                "reference_link": getattr(ua, "reference_link", ""),
                "learning_source": getattr(ua, "learning_source", ""),
            }
        )

    score_percentage = (correct_count / total_questions) * 100 if total_questions else 0

    # Performance feedback
    if score_percentage >= 80:
        performance = "Excellent! 🌟"
    elif score_percentage >= 60:
        performance = "Good Job! 👍"
    elif score_percentage >= 40:
        performance = "Not Bad! 📚 Keep practicing!"
    else:
        performance = "Keep Learning! 💪"

    return render(
        request,
        "quizzes/quiz_results.html",
        {
            "answers": result_list,
            "attempt": attempt,
            "correct_count": correct_count,
            "total_questions": total_questions,
            "score_percentage": score_percentage,
            "performance": performance,
        },
    )


@login_required
def categories_view(request):
    """
    Display all available quiz categories
    """
    categories = Category.objects.all().prefetch_related("subcategories")

    context = {
        "categories": categories,
    }
    return render(request, "quizzes/categories.html", context)


@require_POST
@login_required
def generate_explanation_ajax(request):
    """Generate and cache an explanation for an answer owned by the signed-in user."""
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)

    answer_id = data.get("answer_id")
    if not answer_id:
        return JsonResponse({"success": False, "error": "Missing answer_id."}, status=400)

    try:
        user_answer = UserAnswer.objects.select_related("question").get(
            pk=answer_id,
            attempt__user=request.user,
        )
    except (UserAnswer.DoesNotExist, ValueError, TypeError):
        return JsonResponse({"success": False, "error": "Answer not found."}, status=404)

    if user_answer.explanation:
        return JsonResponse(
            {"success": True, "explanation": user_answer.explanation, "cached": True}
        )

    try:
        explanation = call_ai_explanation_api(
            user_answer.question.question_text,
            user_answer.question.answer,
            user_answer.user_answer,
        )
    except Exception:
        logger.exception("Explanation generation failed for answer %s", user_answer.pk)
        return JsonResponse({"success": False, "error": "AI generation failed."}, status=502)

    user_answer.explanation = explanation
    user_answer.save(update_fields=["explanation"])
    return JsonResponse({"success": True, "explanation": explanation, "cached": False})

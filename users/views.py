import json
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Prefetch, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from quizzes.models import (
    AIQuestion,
    Category,
    QuestionFeedback,
    UserActivity,
    UserAnswer,
    UserQuizAttempt,
)

from .forms import ProfileUpdateForm, UserRegisterForm, UserUpdateForm
from .models import Profile

# ============= AUTH VIEWS =============


def home_view(request):
    """Home page view"""
    return render(request, "users/home.html")


def register_view(request):
    """User registration view"""
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        username = request.POST.get("username")

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(
                request, f"The username '{username}' is already taken. Please choose another one."
            )
            return render(request, "users/register.html", {"form": form})

        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            messages.success(
                request, f"Account created successfully for {user.username}! 🎉 Please log in."
            )
            return redirect("home")
        else:
            return render(request, "users/register.html", {"form": form})
    else:
        form = UserRegisterForm()
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    """User login view"""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        remember = request.POST.get("remember")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if not remember:
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(1209600)
            messages.success(request, "Login successful! Welcome back.")
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, "users/login.html")

    return render(request, "users/login.html")


@require_POST
def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect("home")


@login_required
def profile_view(request):
    """
    Profile view and handler:
      - Handles profile update (username, email, avatar, bio)
      - Handles password change via PasswordChangeForm
      - Computes safe XP / level / progress from quiz attempts
      - Builds a 28-day activity heatmap from UserActivity
      - Derives simple badges from activity/stats (safe defaults)
    """
    user = request.user

    # Ensure profile exists
    Profile.objects.get_or_create(user=user)

    # Initialize forms
    u_form = UserUpdateForm(instance=user)
    p_form = ProfileUpdateForm(instance=user.profile)
    pw_form = PasswordChangeForm(user=request.user)

    # Decide which form was submitted using a hidden input name
    if request.method == "POST":
        # Distinguish between forms by a hidden input 'form_type'
        form_type = request.POST.get("form_type", "profile")

        if form_type == "profile":
            u_form = UserUpdateForm(request.POST, instance=user)
            p_form = ProfileUpdateForm(request.POST, request.FILES, instance=user.profile)
            if u_form.is_valid() and p_form.is_valid():
                u_form.save()
                p_form.save()
                messages.success(request, "✅ Your profile has been updated successfully!")
                return redirect("profile")
            else:
                messages.error(request, "Please fix the errors in the form.")
        elif form_type == "password":
            pw_form = PasswordChangeForm(user=request.user, data=request.POST)
            # Keep u_form and p_form so the page re-renders consistently
            if pw_form.is_valid():
                user = pw_form.save()
                # Important: keep the user logged in after password change
                update_session_auth_hash(request, user)
                messages.success(request, "✅ Your password has been updated successfully.")
                return redirect("profile")
            else:
                messages.error(request, "Please fix the password errors.")

    # ------------------ Stats / XP / Heatmap (defensive) ------------------
    # Completed attempts
    attempts = UserQuizAttempt.objects.filter(user=user, completed=True)
    total_quizzes = attempts.count()

    # Average score
    avg_score_value = attempts.aggregate(avg=Avg("score_percentage"))["avg"]
    avg_score = round(avg_score_value, 2) if avg_score_value else 0

    # Rank (safe)
    ranked_users = (
        UserQuizAttempt.objects.filter(completed=True)
        .values("user")
        .annotate(avg_score=Avg("score_percentage"))
        .order_by("-avg_score")
    )
    user_rank = "-"
    for idx, entry in enumerate(ranked_users, start=1):
        if entry["user"] == user.id:
            user_rank = idx
            break

    # XP calculation (simple derived metric)
    # XP = sum of score percentages (rounded), fallback to 0
    xp_current = int(attempts.aggregate(total=Sum("score_percentage"))["total"] or 0)
    # xp_target: set relative to activity; at least 1000
    xp_target = max(1000, total_quizzes * 200, 1000)
    xp_percent = int((xp_current / max(1, xp_target)) * 100)
    xp_percent = max(0, min(100, xp_percent))

    # Level label (very simple)
    if xp_percent >= 90:
        level = "Master"
    elif xp_percent >= 70:
        level = "Expert"
    elif xp_percent >= 40:
        level = "Intermediate"
    else:
        level = "Learner"

    # Heatmap for last 28 days (using UserActivity timestamp__date)
    heatmap_days = 28
    today = timezone.now().date()
    heatmap_grid = []
    start_date = today - timedelta(days=heatmap_days - 1)
    activity_counts = dict(
        UserActivity.objects.filter(
            user=user,
            timestamp__date__gte=start_date,
            timestamp__date__lte=today,
        )
        .values("timestamp__date")
        .annotate(count=Count("id"))
        .values_list("timestamp__date", "count")
    )
    heatmap_counts = []
    for i in range(heatmap_days - 1, -1, -1):
        d = today - timedelta(days=i)
        cnt = activity_counts.get(d, 0)
        heatmap_counts.append(cnt)
        # map count to color (same palette as template)
        if cnt == 0:
            color = "#e4e8ed"
        elif cnt == 1:
            color = "#c9d6ff"
        elif cnt <= 3:
            color = "#8F85FF"
        elif cnt <= 6:
            color = "#6C63FF"
        else:
            color = "#4533A5"
        heatmap_grid.append({"date": d.isoformat(), "count": cnt, "color": color})

    # Badges: derive some simple badges from user stats (safe)
    badges = []
    try:
        # Beginner badge if at least 1 quiz
        badges.append(
            {
                "name": "Beginner",
                "icon": "bi-star-fill",
                "level": "bronze",
                "earned": total_quizzes >= 1,
            }
        )
        # Consistency badge if had activity 7+ days in last 28
        active_days = sum(1 for c in heatmap_counts if c > 0)
        badges.append(
            {
                "name": "Consistent Learner",
                "icon": "bi-fire",
                "level": "silver",
                "earned": active_days >= 7,
            }
        )
        # High Performer if avg_score >= 80
        badges.append(
            {
                "name": "High Performer",
                "icon": "bi-award-fill",
                "level": "gold",
                "earned": avg_score >= 80,
            }
        )
    except Exception:
        badges = [
            {"name": "Beginner", "icon": "bi-star-fill", "level": "bronze", "earned": True},
            {"name": "Consistent", "icon": "bi-fire", "level": "silver", "earned": False},
            {"name": "Top Scorer", "icon": "bi-award-fill", "level": "gold", "earned": False},
        ]

    # Context (include forms, stats, xp, heatmap, badges)
    context = {
        "u_form": u_form,
        "p_form": p_form,
        "pw_form": pw_form,
        "total_quizzes": total_quizzes,
        "avg_score": avg_score,
        "user_rank": user_rank,
        "xp_current": xp_current,
        "xp_target": xp_target,
        "xp_percent": xp_percent,
        "level": level,
        "heatmap_grid": heatmap_grid,
        "heatmap_data": json.dumps(heatmap_counts),
        "badges": badges,
    }

    return render(request, "users/profile.html", context)


# ============= QUIZ/DASHBOARD VIEWS =============


def categories_view(request):
    """Categories page view"""
    categories = Category.objects.all().prefetch_related("subcategories")
    return render(request, "quizzes/categories.html", {"categories": categories})


@login_required
def my_quizzes_view(request):
    user = request.user
    attempts = UserQuizAttempt.objects.filter(user=user)

    # Filters
    category = request.GET.get("category")
    subcategory = request.GET.get("subcategory")
    search = request.GET.get("search")
    rows = request.GET.get("rows", "10")
    page_number = request.GET.get("page", 1)

    if category:
        attempts = attempts.filter(category__iexact=category)
    if subcategory:
        attempts = attempts.filter(subcategory__iexact=subcategory)
    if search:
        attempts = attempts.filter(Q(category__icontains=search) | Q(subcategory__icontains=search))

    completed = attempts.filter(completed=True).order_by("-completed_at")
    ongoing = attempts.filter(completed=False).order_by("-started_at")

    # Stats for dashboard
    completed_attempts = UserQuizAttempt.objects.filter(user=user, completed=True)
    total_quizzes = completed_attempts.count()
    avg_score = completed_attempts.aggregate(Avg("score_percentage"))["score_percentage__avg"] or 0
    total_time_seconds = sum(
        (a.completed_at - a.started_at).total_seconds()
        for a in completed_attempts
        if a.completed_at and a.started_at
    )
    total_time_str = f"{int(total_time_seconds // 60)} min"

    # Category breakdown (pie chart)
    category_stats = list(
        completed_attempts.values("category").annotate(
            avg=Avg("score_percentage"), count=Count("id")
        )
    )
    pie_labels = [c["category"] for c in category_stats]
    pie_data = [c["count"] for c in category_stats]
    pie_json = {
        "labels": pie_labels,
        "datasets": [
            {
                "label": "Quiz Count",
                "data": pie_data,
                "backgroundColor": [
                    "#2e83ff",
                    "#46e6b6",
                    "#ffab00",
                    "#e64b3c",
                    "#c03cbf",
                    "#3cbe7a",
                    "#FFD642",
                    "#A3A3FB",
                ],
            }
        ],
    }

    # Score Progress (line chart, last 8 weeks)
    today = timezone.now().date()
    week_labels = []
    week_scores = []
    for i in range(7, -1, -1):  # last 8 weeks (oldest first)
        week_start = today - timedelta(days=7 * i)
        week_end = week_start + timedelta(days=6)
        avg_score_wk = (
            completed_attempts.filter(
                completed_at__date__gte=week_start, completed_at__date__lte=week_end
            ).aggregate(val=Avg("score_percentage"))["val"]
            or 0
        )
        week_labels.append(week_start.strftime("Week %W"))
        week_scores.append(round(avg_score_wk, 2))
    score_progress_data = {
        "labels": week_labels,
        "datasets": [
            {
                "label": "Avg Score",
                "data": week_scores,
                "borderColor": "#46A0FF",
                "backgroundColor": "#46A0FF22",
                "tension": 0.2,
                "fill": True,
                "pointRadius": 4,
            }
        ],
    }

    # Time Spent Analytics (bar chart, last 8 weeks)
    time_spent_per_week = []
    for i in range(7, -1, -1):
        week_start = today - timedelta(days=7 * i)
        week_end = week_start + timedelta(days=6)
        attempts_wk = completed_attempts.filter(
            completed_at__date__gte=week_start, completed_at__date__lte=week_end
        )
        total_seconds_wk = sum(
            (a.completed_at - a.started_at).total_seconds()
            for a in attempts_wk
            if a.completed_at and a.started_at
        )
        time_spent_per_week.append(round(total_seconds_wk / 60, 2))  # MINUTES
    time_spent_data = {
        "labels": week_labels,
        "datasets": [
            {"label": "Minutes Spent", "data": time_spent_per_week, "backgroundColor": "#FFD642"}
        ],
    }

    # Best and Needs Improvement
    best_attempt = completed_attempts.order_by("-score_percentage").first()
    needs_improve = completed_attempts.order_by("score_percentage").first()

    # Recent Activities (last 10)
    recent_activities = UserActivity.objects.filter(user=user).order_by("-timestamp")[:5]

    # Pagination logic
    if str(rows) == "All":
        rows_count = completed.count() or 1
    else:
        try:
            rows_count = int(rows)
        except ValueError:
            rows_count = 10

    paginator = Paginator(completed, rows_count)
    completed_page = paginator.get_page(page_number)

    # Calculate time taken string for each attempt
    attempts_with_time = []
    for attempt in completed_page:
        if attempt.started_at and attempt.completed_at:
            delta = attempt.completed_at - attempt.started_at
            if delta.total_seconds() < 60:
                time_taken_str = f"{int(delta.total_seconds())} sec"
            elif delta.total_seconds() < 3600:
                mins = int(delta.total_seconds() // 60)
                time_taken_str = f"{mins} min"
            else:
                hours = int(delta.total_seconds() // 3600)
                mins = int((delta.total_seconds() % 3600) // 60)
                time_taken_str = f"{hours} hr {mins} min"
        else:
            time_taken_str = "-"
        attempt.time_taken_str = time_taken_str
        attempts_with_time.append(attempt)

    categories = (
        UserQuizAttempt.objects.filter(user=user).values_list("category", flat=True).distinct()
    )
    subcategories = (
        UserQuizAttempt.objects.filter(user=user).values_list("subcategory", flat=True).distinct()
    )

    context = {
        "completed_quizzes": attempts_with_time,
        "completed_page": completed_page,
        "ongoing_quizzes": ongoing,
        "categories": categories,
        "subcategories": subcategories,
        "page_obj": completed_page,
        "rows": rows,
        "total_quizzes": total_quizzes,
        "avg_score": avg_score,
        "total_time_str": total_time_str,
        "pie_data": pie_json,
        "score_progress_data": score_progress_data,
        "time_spent_data": time_spent_data,
        "recent_activities": recent_activities,
        "best_attempt": best_attempt,
        "needs_improve": needs_improve,
    }

    return render(request, "users/dashboard.html", context)


# ============= QUIZ REVIEW/FEEDBACK VIEWS =============


@login_required
def review_quiz_view(request, attempt_id):
    attempt = get_object_or_404(UserQuizAttempt, id=attempt_id, user=request.user)
    feedback_for_user = QuestionFeedback.objects.filter(user=request.user).order_by("-id")
    answers = (
        UserAnswer.objects.filter(attempt=attempt)
        .select_related("question")
        .prefetch_related(
            Prefetch(
                "question__feedbacks",
                queryset=feedback_for_user,
                to_attr="feedback_for_user",
            )
        )
        .order_by("id")
    )
    questions = []
    for answer in answers:
        feedback_items = answer.question.feedback_for_user
        feedback = feedback_items[0] if feedback_items else None
        questions.append(
            {
                "id": answer.question.id,
                "text": answer.question.question_text,
                "user_answer": answer.user_answer,
                "correct_answer": answer.question.answer,
                "is_correct": answer.is_correct,
                "explanation": answer.explanation,
                "reference_link": getattr(answer, "reference_link", ""),
                "learning_source": getattr(answer, "learning_source", ""),
                "user_feedback": feedback.feedback_type if feedback else "",
                "user_text_feedback": feedback.feedback_text
                if (feedback and feedback.feedback_text)
                else "",
            }
        )

    # --- Calculate time taken string ---
    if attempt.started_at and attempt.completed_at:
        delta = attempt.completed_at - attempt.started_at
        if delta.total_seconds() < 60:
            time_taken_str = f"{int(delta.total_seconds())} sec"
        elif delta.total_seconds() < 3600:
            mins = int(delta.total_seconds() // 60)
            time_taken_str = f"{mins} min"
        else:
            hours = int(delta.total_seconds() // 3600)
            mins = int((delta.total_seconds() % 3600) // 60)
            time_taken_str = f"{hours} hr {mins} min"
    else:
        time_taken_str = "-"

    context = {
        "attempt": attempt,
        "questions": questions,
        "time_taken_str": time_taken_str,  # pass it to template!
    }
    return render(request, "users/review_quiz.html", context)


@login_required
@require_POST
def retake_quiz_view(request, attempt_id):
    """Allow user to retake the same quiz by creating a new attempt"""
    try:
        old_attempt = UserQuizAttempt.objects.get(id=attempt_id, user=request.user)
    except UserQuizAttempt.DoesNotExist:
        return redirect("categories")

    question_ids = list(old_attempt.answers.order_by("id").values_list("question_id", flat=True))
    if not question_ids:
        question_ids = list(
            AIQuestion.objects.filter(
                category=old_attempt.category,
                subcategory=old_attempt.subcategory,
                difficulty=old_attempt.difficulty,
            )
            .order_by("-created_at")
            .values_list("id", flat=True)[:10]
        )
    if not question_ids:
        return redirect("categories")

    # Create new attempt with same parameters
    new_attempt = UserQuizAttempt.objects.create(
        user=request.user,
        category=old_attempt.category,
        subcategory=old_attempt.subcategory,
        difficulty=old_attempt.difficulty,
        started_at=timezone.now(),
        completed=False,
        score_percentage=0,
    )

    UserActivity.objects.create(
        user=request.user,
        activity_type="Quiz Retaken",
        description=f"Retook quiz in {old_attempt.category} ({old_attempt.subcategory})",
    )

    # ✅ Store session data for quiz
    request.session["current_attempt_id"] = new_attempt.id
    request.session["ai_category"] = old_attempt.category
    request.session["ai_subcategory"] = old_attempt.subcategory
    request.session["ai_difficulty"] = old_attempt.difficulty
    request.session["ai_num_questions"] = len(question_ids)
    request.session["pending_quiz_question_ids"] = question_ids

    # Redirect to categories to select difficulty/questions again
    # Or directly to quiz_start
    return redirect("quiz_start")


@login_required
@require_POST
def continue_quiz_view(request, attempt_id):
    """Allow user to continue an ongoing quiz"""
    try:
        attempt = UserQuizAttempt.objects.get(id=attempt_id, user=request.user, completed=False)

        UserActivity.objects.create(
            user=request.user,
            activity_type="Quiz Continued",
            description=f"Continued quiz in {attempt.category} ({attempt.subcategory})",
        )

        request.session["current_attempt_id"] = attempt.id
        request.session["ai_category"] = attempt.category
        request.session["ai_subcategory"] = attempt.subcategory
        request.session["ai_difficulty"] = attempt.difficulty

        current_ids = request.session.get("quiz_question_ids", [])
        matching_ids = set(
            AIQuestion.objects.filter(
                pk__in=current_ids,
                category=attempt.category,
                subcategory=attempt.subcategory,
                difficulty=attempt.difficulty,
            ).values_list("id", flat=True)
        )
        question_ids = [question_id for question_id in current_ids if question_id in matching_ids]
        if not question_ids:
            question_ids = list(
                attempt.answers.order_by("id").values_list("question_id", flat=True)
            )
        if not question_ids:
            question_ids = list(
                AIQuestion.objects.filter(
                    category=attempt.category,
                    subcategory=attempt.subcategory,
                    difficulty=attempt.difficulty,
                )
                .order_by("-created_at")
                .values_list("id", flat=True)[:10]
            )
        if not question_ids:
            return redirect("categories")

        request.session["ai_num_questions"] = len(question_ids)
        request.session["pending_quiz_question_ids"] = question_ids
        return redirect("quiz_start")
    except UserQuizAttempt.DoesNotExist:
        # Redirect to dashboard if attempt not found
        return redirect("my_quizzes")


@login_required
@require_POST
def give_feedback(request, answer_id):
    """Record if an answer explanation was helpful"""
    answer = get_object_or_404(UserAnswer, id=answer_id, attempt__user=request.user)
    helpful = request.POST.get("helpful") == "true"
    answer.helpful_feedback = helpful
    answer.save(update_fields=["helpful_feedback"])
    return_to = request.META.get("HTTP_REFERER", "")
    if not url_has_allowed_host_and_scheme(
        return_to,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return_to = "my_quizzes"
    return redirect(return_to)


@login_required
def quiz_history_view(request):
    user = request.user
    base_attempts = UserQuizAttempt.objects.filter(user=user)

    # Get filter and sort params
    category = request.GET.get("category", "").strip()
    search = request.GET.get("search", "").strip()
    sort = request.GET.get("sort", "")
    rows = request.GET.get("rows", "10").strip().lower()
    page_number = request.GET.get("page", 1)

    # --- FILTERS (only for completed) ---
    completed_attempts = base_attempts.filter(completed=True)
    if category:
        completed_attempts = completed_attempts.filter(category__iexact=category)
    if search:
        completed_attempts = completed_attempts.filter(
            Q(category__icontains=search) | Q(score_percentage__icontains=search)
        )

    # --- SORTING ---
    if sort == "oldest":
        completed_attempts = completed_attempts.order_by("completed_at")
    elif sort == "highest":
        completed_attempts = completed_attempts.order_by("-score_percentage", "-completed_at")
    elif sort == "lowest":
        completed_attempts = completed_attempts.order_by("score_percentage", "-completed_at")
    elif sort == "alpha":
        completed_attempts = completed_attempts.order_by("category", "-completed_at")
    else:  # Newest (default)
        completed_attempts = completed_attempts.order_by("-completed_at")

    # --- PAGINATION ---
    if rows in ("all", "100"):
        rows_count = completed_attempts.count() or 1
    else:
        try:
            rows_count = int(rows)
        except ValueError:
            rows_count = 10
    paginator = Paginator(completed_attempts, rows_count)
    completed_page = paginator.get_page(page_number)

    # --- Calculate time taken for each attempt ---
    attempts_with_time = []
    for attempt in completed_page:
        if attempt.started_at and attempt.completed_at:
            delta = attempt.completed_at - attempt.started_at
            if delta.total_seconds() < 60:
                time_taken_str = f"{int(delta.total_seconds())} sec"
            elif delta.total_seconds() < 3600:
                mins = int(delta.total_seconds() // 60)
                time_taken_str = f"{mins} min"
            else:
                hours = int(delta.total_seconds() // 3600)
                mins = int((delta.total_seconds() % 3600) // 60)
                time_taken_str = f"{hours} hr {mins} min"
        else:
            time_taken_str = "-"
        attempt.time_taken_str = time_taken_str
        attempts_with_time.append(attempt)

    # --- Ongoing: always unfiltered ---
    ongoing_quizzes = base_attempts.filter(completed=False).order_by("-started_at")

    # --- Categories for filter dropdown ---
    categories = (
        UserQuizAttempt.objects.filter(user=user).values_list("category", flat=True).distinct()
    )

    context = {
        "completed_quizzes": attempts_with_time,
        "completed_page": completed_page,
        "ongoing_quizzes": ongoing_quizzes,
        "categories": categories,
        "category": category,
        "search": search,
        "rows": rows,
        "sort": sort,
    }
    return render(request, "users/history.html", context)


# ============= FEEDBACK VIEWS (AJAX) =============


@login_required
@require_POST
def submit_feedback_view(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)

    question_id = data.get("question_id")
    feedback_type = data.get("feedback_type")
    allowed_feedback = {choice[0] for choice in QuestionFeedback.FEEDBACK_CHOICES}
    if not question_id or feedback_type not in allowed_feedback:
        return JsonResponse({"success": False, "error": "Invalid feedback data."}, status=400)

    try:
        question = AIQuestion.objects.get(pk=question_id)
    except (AIQuestion.DoesNotExist, ValueError, TypeError):
        return JsonResponse({"success": False, "error": "Question not found."}, status=404)

    feedback = (
        QuestionFeedback.objects.filter(user=request.user, question=question)
        .order_by("-id")
        .first()
    )
    if feedback:
        feedback.feedback_type = feedback_type
        feedback.save(update_fields=["feedback_type"])
    else:
        QuestionFeedback.objects.create(
            user=request.user,
            question=question,
            feedback_type=feedback_type,
        )
    return JsonResponse({"success": True})


@login_required
@require_POST
def submit_text_feedback_view(request):
    """Save text feedback via AJAX (updates or creates)"""
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"success": False, "error": "Invalid JSON body."}, status=400)

    question_id = data.get("question_id")
    feedback_text = data.get("feedback_text")
    if (
        not question_id
        or not isinstance(feedback_text, str)
        or not feedback_text.strip()
        or len(feedback_text) > 2000
    ):
        return JsonResponse({"success": False, "error": "Invalid feedback text."}, status=400)

    try:
        question = AIQuestion.objects.get(pk=question_id)
    except (AIQuestion.DoesNotExist, ValueError, TypeError):
        return JsonResponse({"success": False, "error": "Question not found."}, status=404)

    feedback = (
        QuestionFeedback.objects.filter(user=request.user, question=question)
        .order_by("-id")
        .first()
    )
    if feedback:
        feedback.feedback_text = feedback_text.strip()
        feedback.feedback_type = "text"
        feedback.save(update_fields=["feedback_text", "feedback_type"])
    else:
        QuestionFeedback.objects.create(
            user=request.user,
            question=question,
            feedback_text=feedback_text.strip(),
            feedback_type="text",
        )
    return JsonResponse({"success": True})


@login_required
def help_view(request):
    return render(request, "users/help.html")


@login_required
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password updated successfully!")
            return redirect("profile")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, "users/change_password.html", {"form": form})

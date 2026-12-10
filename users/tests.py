import json
from datetime import timedelta
from urllib.parse import urlsplit

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from quizzes.models import AIQuestion, QuestionFeedback, UserActivity, UserAnswer, UserQuizAttempt
from users.forms import ProfileUpdateForm


class AuthenticationAndProfileTests(TestCase):
    password = "M0dern!Secure-Quiz-Value-2026"

    def setUp(self):
        self.user = User.objects.create_user(
            username="learner",
            email="learner@example.test",
            password=self.password,
        )
        self.other_user = User.objects.create_user(
            username="other",
            email="other@example.test",
            password=self.password,
        )

    def test_public_auth_pages_render(self):
        for route_name in ("home", "register", "login", "categories"):
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)

    def test_registration_creates_user_and_profile(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new_learner",
                "email": "new@example.test",
                "password1": self.password,
                "password2": self.password,
            },
        )

        self.assertRedirects(response, reverse("home"))
        registered = User.objects.get(username="new_learner")
        self.assertEqual(registered.email, "new@example.test")
        self.assertTrue(registered.profile)

    def test_user_creation_signal_creates_profile(self):
        user = User.objects.create_user("signal_learner", password=self.password)

        self.assertEqual(user.profile.user_id, user.pk)

    def test_registration_rejects_duplicate_username(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": self.user.username,
                "email": "duplicate@example.test",
                "password1": self.password,
                "password2": self.password,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username=self.user.username).count(), 1)

    def test_login_accepts_valid_credentials(self):
        response = self.client.post(
            reverse("login"),
            {"username": self.user.username, "password": self.password},
        )

        self.assertRedirects(response, reverse("home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_login_rejects_invalid_credentials(self):
        response = self.client.post(
            reverse("login"),
            {"username": self.user.username, "password": "incorrect"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_remember_flag_sets_two_week_expiry(self):
        response = self.client.post(
            reverse("login"),
            {"username": self.user.username, "password": self.password, "remember": "on"},
        )

        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.session.get_expiry_age(), 1209600)

    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_private_pages_redirect_anonymous_visitors(self):
        for route_name in (
            "profile",
            "my_quizzes",
            "history",
            "change_password",
            "help_page",
        ):
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 302)
                self.assertEqual(urlsplit(response["Location"]).path, reverse("login"))

    def test_help_page_renders_for_authenticated_user(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("help_page"))

        self.assertEqual(response.status_code, 200)

    def test_password_reset_pages_are_registered(self):
        self.assertEqual(self.client.get(reverse("password_reset")).status_code, 200)
        self.assertEqual(self.client.get(reverse("password_reset_done")).status_code, 200)
        self.assertIn(
            self.client.get(
                reverse("password_reset_confirm", args=["dGVzdA", "invalid-token"])
            ).status_code,
            (200, 302),
        )
        self.assertEqual(self.client.get(reverse("password_reset_complete")).status_code, 200)

    def test_change_password_updates_the_authenticated_user(self):
        self.client.force_login(self.user)
        new_password = "Another!Strong-Password-2026"

        response = self.client.post(
            reverse("change_password"),
            {
                "old_password": self.password,
                "new_password1": new_password,
                "new_password2": new_password,
            },
        )

        self.assertRedirects(response, reverse("profile"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    def test_change_password_renders_and_rejects_an_incorrect_old_password(self):
        self.client.force_login(self.user)

        page = self.client.get(reverse("change_password"))
        rejected = self.client.post(
            reverse("change_password"),
            {
                "old_password": "incorrect",
                "new_password1": "Another!Strong-Password-2026",
                "new_password2": "Another!Strong-Password-2026",
            },
        )

        self.assertEqual(page.status_code, 200)
        self.assertEqual(rejected.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.password))

    def test_profile_password_form_updates_the_password(self):
        self.client.force_login(self.user)
        new_password = "Profile!Password-Change-2026"

        response = self.client.post(
            reverse("profile"),
            {
                "form_type": "password",
                "old_password": self.password,
                "new_password1": new_password,
                "new_password2": new_password,
            },
        )

        self.assertRedirects(response, reverse("profile"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    def test_profile_password_form_rejects_incorrect_old_password(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("profile"),
            {
                "form_type": "password",
                "old_password": "incorrect",
                "new_password1": "Another!Strong-Password-2026",
                "new_password2": "Another!Strong-Password-2026",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.password))

    def test_invalid_profile_update_preserves_existing_values(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("profile"),
            {
                "form_type": "profile",
                "username": "",
                "email": "not-an-email",
                "bio": "Should not be saved.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "learner")
        self.assertEqual(self.user.email, "learner@example.test")
        self.assertNotEqual(self.user.profile.bio, "Should not be saved.")

    def test_authenticated_profile_page_renders(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user.username)

    def test_profile_statistics_and_activity_heatmap(self):
        UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            completed=True,
            score_percentage=85,
        )
        now = timezone.now()
        activity_counts = [8, 6, 4, 3, 2, 1, 1, 1]
        for day_offset, count in enumerate(activity_counts):
            for _ in range(count):
                activity = UserActivity.objects.create(
                    user=self.user,
                    activity_type="Practice",
                    description="Synthetic test activity",
                )
                UserActivity.objects.filter(pk=activity.pk).update(
                    timestamp=now - timedelta(days=day_offset)
                )
        self.client.force_login(self.user)

        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["user_rank"], 1)
        self.assertEqual(response.context["total_quizzes"], 1)
        self.assertEqual(len(response.context["heatmap_grid"]), 28)
        self.assertEqual(
            {day["color"] for day in response.context["heatmap_grid"]},
            {"#e4e8ed", "#c9d6ff", "#8F85FF", "#6C63FF", "#4533A5"},
        )
        self.assertTrue(response.context["badges"][1]["earned"])

    def test_profile_form_updates_user_and_profile(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("profile"),
            {
                "form_type": "profile",
                "username": "updated_learner",
                "email": "updated@example.test",
                "bio": "A short learner bio.",
            },
        )

        self.assertRedirects(response, reverse("profile"))
        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.username, "updated_learner")
        self.assertEqual(self.user.email, "updated@example.test")
        self.assertEqual(self.user.profile.bio, "A short learner bio.")

    def test_profile_form_rejects_avatar_over_size_limit(self):
        avatar = SimpleUploadedFile(
            "oversized.jpg",
            b"x" * (5 * 1024 * 1024 + 1),
            content_type="image/jpeg",
        )
        form = ProfileUpdateForm()
        form.cleaned_data = {"avatar": avatar}

        with self.assertRaises(ValidationError):
            form.clean_avatar()

    def test_review_page_hides_another_users_attempt(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.other_user,
            category="Private Category",
            subcategory="Private Subcategory",
            difficulty="Easy",
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse("review_quiz", args=[attempt.pk]))

        self.assertEqual(response.status_code, 404)

    def test_answer_feedback_cannot_modify_another_users_answer(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.other_user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
        )
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        answer = UserAnswer.objects.create(
            attempt=attempt,
            question=question,
            user_answer="Joules",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("give_feedback", args=[answer.pk]),
            {"helpful": "true"},
        )

        self.assertEqual(response.status_code, 404)
        answer.refresh_from_db()
        self.assertIsNone(answer.helpful_feedback)

    def test_owner_can_submit_answer_helpfulness_feedback(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
        )
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        answer = UserAnswer.objects.create(
            attempt=attempt,
            question=question,
            user_answer="Joules",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("give_feedback", args=[answer.pk]),
            {"helpful": "true"},
        )

        self.assertRedirects(response, reverse("my_quizzes"))
        answer.refresh_from_db()
        self.assertTrue(answer.helpful_feedback)

    def test_answer_helpfulness_redirects_only_to_a_safe_local_referrer(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
        )
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        answer = UserAnswer.objects.create(
            attempt=attempt,
            question=question,
            user_answer="Joules",
        )
        self.client.force_login(self.user)

        safe = self.client.post(
            reverse("give_feedback", args=[answer.pk]),
            {"helpful": "false"},
            HTTP_REFERER=reverse("history"),
        )
        unsafe = self.client.post(
            reverse("give_feedback", args=[answer.pk]),
            {"helpful": "true"},
            HTTP_REFERER="https://malicious.example/",
        )

        self.assertRedirects(safe, reverse("history"))
        self.assertRedirects(unsafe, reverse("my_quizzes"))

    def test_owner_can_review_a_quiz(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            completed=True,
        )
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        UserAnswer.objects.create(
            attempt=attempt,
            question=question,
            user_answer="Newtons",
            is_correct=True,
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse("review_quiz", args=[attempt.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, question.question_text)

    def test_retake_post_creates_a_new_owned_attempt(self):
        old_attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            completed=True,
        )
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("retake_quiz", args=[old_attempt.pk]))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(UserQuizAttempt.objects.filter(user=self.user).count(), 2)
        self.assertEqual(self.client.session["pending_quiz_question_ids"], [question.pk])

    def test_continue_post_resumes_an_owned_attempt(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            completed=False,
        )
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("continue_quiz", args=[attempt.pk]))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session["current_attempt_id"], attempt.pk)
        self.assertEqual(self.client.session["pending_quiz_question_ids"], [question.pk])

    def test_owner_can_submit_text_feedback(self):
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submit_text_feedback"),
            data=json.dumps({"question_id": question.pk, "feedback_text": "Clear explanation."}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        feedback = QuestionFeedback.objects.get(user=self.user, question=question)
        self.assertEqual(feedback.feedback_type, "text")
        self.assertEqual(feedback.feedback_text, "Clear explanation.")

    def test_feedback_endpoint_rejects_malformed_json(self):
        self.client.force_login(self.user)

        for body in ("{invalid", "[]"):
            with self.subTest(body=body):
                response = self.client.post(
                    reverse("submit_feedback"),
                    data=body,
                    content_type="application/json",
                )

                self.assertEqual(response.status_code, 400)
                self.assertFalse(response.json()["success"])

    def test_feedback_endpoint_validates_and_saves_feedback(self):
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("submit_feedback"),
            data=json.dumps({"question_id": question.pk, "feedback_type": "helpful"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        feedback = QuestionFeedback.objects.get(user=self.user, question=question)
        self.assertEqual(feedback.feedback_type, "helpful")

    def test_feedback_endpoint_enforces_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        response = csrf_client.post(
            reverse("submit_feedback"),
            data=json.dumps({"question_id": 1, "feedback_type": "helpful"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)

    def test_dashboard_only_lists_the_signed_in_users_categories(self):
        UserQuizAttempt.objects.create(
            user=self.user,
            category="My Category",
            subcategory="My Subcategory",
            difficulty="Easy",
            completed=True,
        )
        UserQuizAttempt.objects.create(
            user=self.other_user,
            category="Another Users Private Category",
            subcategory="Private Subcategory",
            difficulty="Easy",
            completed=True,
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse("my_quizzes"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My Category")
        self.assertNotContains(response, "Another Users Private Category")

    def test_dashboard_calculates_completed_and_ongoing_attempt_summaries(self):
        now = timezone.now()
        completed = UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            completed=True,
            score_percentage=85,
        )
        UserQuizAttempt.objects.filter(pk=completed.pk).update(
            started_at=now - timedelta(minutes=3),
            completed_at=now,
        )
        UserQuizAttempt.objects.create(
            user=self.user,
            category="Science",
            subcategory="Physics",
            difficulty="Hard",
            completed=False,
        )
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("my_quizzes"),
            {"category": "Science", "subcategory": "Physics", "search": "Science", "rows": "All"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_quizzes"], 1)
        self.assertEqual(response.context["total_time_str"], "3 min")
        self.assertEqual(len(response.context["completed_quizzes"]), 1)
        self.assertEqual(response.context["ongoing_quizzes"].count(), 1)

    def test_history_filters_sorts_and_handles_invalid_page_size(self):
        now = timezone.now()
        for category, score, offset in (
            ("Science", 90, 0),
            ("Science", 45, 1),
            ("History", 70, 2),
        ):
            attempt = UserQuizAttempt.objects.create(
                user=self.user,
                category=category,
                subcategory="General",
                difficulty="Easy",
                completed=True,
                score_percentage=score,
            )
            UserQuizAttempt.objects.filter(pk=attempt.pk).update(
                started_at=now - timedelta(days=offset + 1),
                completed_at=now - timedelta(days=offset),
            )
        self.client.force_login(self.user)

        for sort in ("oldest", "highest", "lowest", "alpha", "newest"):
            with self.subTest(sort=sort):
                response = self.client.get(
                    reverse("history"),
                    {
                        "category": "Science",
                        "search": "Science",
                        "sort": sort,
                        "rows": "not-a-number",
                        "page": "invalid",
                    },
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["completed_page"].paginator.count, 2)

        all_rows_response = self.client.get(reverse("history"), {"rows": "all"})
        self.assertEqual(all_rows_response.context["completed_page"].paginator.count, 3)

    def test_feedback_updates_existing_rows_and_rejects_invalid_fields(self):
        question = AIQuestion.objects.create(
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            question_text="What is force measured in?",
            options=["Newtons", "Joules", "Watts", "Volts"],
            answer="Newtons",
        )
        feedback = QuestionFeedback.objects.create(
            user=self.user,
            question=question,
            feedback_type="helpful",
        )
        self.client.force_login(self.user)

        updated = self.client.post(
            reverse("submit_feedback"),
            data=json.dumps({"question_id": question.pk, "feedback_type": "not_helpful"}),
            content_type="application/json",
        )
        invalid_type = self.client.post(
            reverse("submit_feedback"),
            data=json.dumps({"question_id": question.pk, "feedback_type": "admin"}),
            content_type="application/json",
        )
        invalid_text = self.client.post(
            reverse("submit_text_feedback"),
            data=json.dumps({"question_id": question.pk, "feedback_text": " " * 2001}),
            content_type="application/json",
        )

        self.assertEqual(updated.status_code, 200)
        feedback.refresh_from_db()
        self.assertEqual(feedback.feedback_type, "not_helpful")
        self.assertEqual(invalid_type.status_code, 400)
        self.assertEqual(invalid_text.status_code, 400)
        self.assertEqual(
            QuestionFeedback.objects.filter(user=self.user, question=question).count(), 1
        )

    def test_retake_redirects_when_no_questions_are_available(self):
        old_attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Unknown",
            subcategory="No questions",
            difficulty="Easy",
            completed=True,
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("retake_quiz", args=[old_attempt.pk]))

        self.assertRedirects(response, reverse("categories"))
        self.assertEqual(UserQuizAttempt.objects.filter(user=self.user).count(), 1)

    def test_retake_redirects_for_an_attempt_owned_by_another_user(self):
        other_attempt = UserQuizAttempt.objects.create(
            user=self.other_user,
            category="Science",
            subcategory="Physics",
            difficulty="Easy",
            completed=True,
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("retake_quiz", args=[other_attempt.pk]))

        self.assertRedirects(response, reverse("categories"))
        self.assertEqual(UserQuizAttempt.objects.filter(user=self.user).count(), 0)

    def test_continue_redirects_when_no_question_set_exists(self):
        attempt = UserQuizAttempt.objects.create(
            user=self.user,
            category="Unknown",
            subcategory="No questions",
            difficulty="Easy",
            completed=False,
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("continue_quiz", args=[attempt.pk]))

        self.assertRedirects(response, reverse("categories"))

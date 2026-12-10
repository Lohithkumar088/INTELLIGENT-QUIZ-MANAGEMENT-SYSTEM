# Authentication and authorization

## Session login

The app uses Django's built-in username/password authentication. Successful login creates a session. The optional `remember` form value controls session expiry: without it the browser session expires when the browser closes; with it expiry is two weeks. Logout is POST-only and clears the session.

## Protected pages and actions

Profiles, password changes, quiz participation, results, personal history, review, feedback, and help require an authenticated user. Querysets for attempts and submitted answer explanations are restricted to the current user. Feedback-for-answer checks ownership through the linked attempt.

## CSRF

Global `CsrfViewMiddleware` remains enabled. State-changing forms must include `{% csrf_token %}`. JSON POST calls must send the CSRF cookie/token using Django's standard header convention (`X-CSRFToken`). Do not exempt session-authenticated write routes.

## Password reset

Django's built-in password reset views are registered. The current email backend is `console.EmailBackend`, which prints mail in local development. Set a real email backend and sender address in a deployment before relying on reset mail. Avoid revealing whether an email belongs to an account in custom messaging.

## Administrator access

`/admin/` uses Django admin permissions. Create a staff administrator through `python manage.py createsuperuser`; do not use account recovery scripts or fixed passwords. Review each registered model's admin exposure before granting staff access.

## Anonymous and unauthorized behavior

Anonymous requests to `login_required` views are redirected to login. A signed-in user requesting another user's review or answer resource receives 404 to avoid exposing whether that private identifier exists.

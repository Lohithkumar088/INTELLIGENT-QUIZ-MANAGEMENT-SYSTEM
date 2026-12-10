# HTTP request examples

These examples show the current browser/session interface. They are not bearer-token API examples. Use an authenticated session and a valid CSRF cookie/token for every POST. Examples assume `http://127.0.0.1:8000` and identifiers from the signed-in user's own data.

## Log in (HTML form)

First GET `/login/` and retain the session/CSRF cookies, then submit the form:

```bash
curl -i -c cookies.txt -b cookies.txt \
  -H 'X-CSRFToken: <csrf-token-from-cookie-or-form>' \
  -d 'username=<username>&password=<password>' \
  http://127.0.0.1:8000/login/
```

The successful response redirects to `/`; invalid credentials render the login page with an error message. Do not put real passwords in shell history.

## Submit question feedback (JSON)

```bash
curl -i -b cookies.txt \
  -H 'Content-Type: application/json' \
  -H 'X-CSRFToken: <csrf-token>' \
  --data '{"question_id": 42, "feedback_type": "helpful"}' \
  http://127.0.0.1:8000/feedback/submit/
```

Success: `{"success": true}`. Invalid JSON or field values return 400; nonexistent question returns 404.

## Submit text feedback (JSON)

```bash
curl -i -b cookies.txt \
  -H 'Content-Type: application/json' \
  -H 'X-CSRFToken: <csrf-token>' \
  --data '{"question_id": 42, "feedback_text": "The explanation was clear."}' \
  http://127.0.0.1:8000/feedback/text/
```

The feedback text must be nonblank and no longer than 2000 characters.

## Generate or retrieve an explanation (JSON)

```bash
curl -i -b cookies.txt \
  -H 'Content-Type: application/json' \
  -H 'X-CSRFToken: <csrf-token>' \
  --data '{"answer_id": 17}' \
  http://127.0.0.1:8000/quizzes/ajax/generate-explanation/
```

The answer must belong to the authenticated user's attempt. A cached answer returns `cached: true`; a fresh provider/service response returns `cached: false`. A provider exception returns 502.

## Complete a quiz

Quiz start and submit depend on the session state established by category selection. Use the rendered form's question field names and choices. Submit the form using a browser or a cookie-preserving client with the hidden CSRF token. The server redirects to `/quizzes/quiz/results/` on success.

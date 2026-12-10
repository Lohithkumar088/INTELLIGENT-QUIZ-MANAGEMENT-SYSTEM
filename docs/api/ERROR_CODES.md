# HTTP and validation errors

The app has mixed HTML and JSON response conventions rather than a unified REST error schema.

| Status / behavior | Where it occurs | Meaning |
|---|---|---|
| 200 HTML | GET pages and invalid HTML forms | Page rendered; form/page may contain validation errors. |
| 200 JSON | Successful feedback/explanation action | JSON body with `success: true`. |
| 302 redirect | Login-required anonymous request, successful form, or recovery path | Redirect to login, results, home, or categories/history as implemented. |
| 400 JSON | Malformed or invalid feedback/explanation JSON | Body includes `success: false` and an error message. |
| 400 text response | Invalid quiz question list or option | Submission contains state or answer not accepted by the active attempt. |
| 403 | CSRF middleware or token failure | POST did not supply a valid CSRF token/origin. |
| 404 | Unknown question/answer or attempt not owned by the user | Resource missing or intentionally hidden by ownership checks. |
| 405 | Unsupported method on POST-only actions | Use POST for logout, retake, continue, answer feedback, quiz submission, and JSON writes. |
| 502 JSON | Explanation provider exception | The optional AI explanation could not be generated. |

Exact HTML status and redirect details can depend on Django authentication configuration and whether a form is valid. Clients should follow redirects for browser flows and inspect `success` on JSON responses.

# Security audit

## Scope

Review covered Django settings, authentication and session flows, user-scoped queries, write methods/CSRF, feedback/explanation JSON actions, quiz submissions, upload validation, seed/mutation scripts, dependencies, logging, Git tracking, and static security tooling.

## Findings and actions

| Severity | Finding | Status |
|---|---|---|
| Critical | A provider API credential was committed in the repository history. Its value is intentionally not reproduced here. | Removed from the working helper; move the key to a secret store and rotate it. Git history remains unchanged. |
| Critical | A committed account-recovery script used a fixed password and changed privileged account/data state. | Replaced by an instruction-only safe stub. If it was ever run on a real system, reset the account credential and review its permissions and affected rows. |
| High | Earlier defaults used a predictable secret fallback, debug mode, and permissive host policy. | Main settings now require a secret in non-debug mode and read debug/hosts/origins from the environment. Production values still need deployment validation. |
| High | Logout was a GET action and state-changing quiz/feedback operations needed request/ownership validation. | Logout, retake, continue, feedback, and quiz submission are POST-protected; CSRF middleware remains enabled. Attempts, answers, and feedback writes are scoped/validated. |
| Medium | Avatar upload lacked a request size cap. | Profile form rejects files above 5 MB; image resizing handles common file errors. Review web server upload limits too. |
| Medium | Chart JSON was marked safe and private dashboard categories were not scoped. | Chart data uses Django `json_script`; user-derived analytics/category filters are scoped. |
| Medium | Build automatically ran data-mutating scripts. | Build no longer seeds or edits accounts. Demo mutators require `DEBUG=True` and an explicit opt-in. |
| Medium | Local SQLite was tracked. | SQLite patterns are ignored. The local file is preserved; Git index removal is staged without deleting the file. |
| Low | Dependencies included unsupported Django and unused extras. | Django moved to the supported 5.2 LTS line and dependencies were constrained/trimmed. Dependency scan results are in the final report. |

## Controls verified in code

- Django CSRF middleware is enabled; unsafe endpoints use POST and tests exercise CSRF rejection.
- Django authentication/session middleware is enabled.
- Personal attempts/reviews/answers are checked against `request.user`.
- Feedback JSON validates object shape, identifiers, choices, and text length.
- Quiz submission checks active attempt ownership, question membership, answer options, maximum count, duplicate IDs, and completed state.
- Model-generated content is escaped by templates; dashboard JSON uses `json_script`.
- Provider credentials are read from environment variables; logs do not intentionally output key values.

## Residual risks and unverified areas

- Historical credentials remain in Git history and must be rotated. No history rewrite was done.
- Production HTTPS, secure cookie, HSTS, proxy, email, host and database settings were not validated in a live deployment. Run `check --deploy` under the actual production settings.
- The user-created `settings_production.py` was untracked before this work and left untouched; its inclusion and contents must be reviewed before deployment.
- SQLite/local media default may not match public-service durability or concurrency needs.
- No real provider credential was used; external network/API behavior was not live-tested.
- Automated security tests are not a substitute for professional penetration testing or a full OWASP assessment.

## Tool results

The latest `Bandit` and `pip-audit` command results, plus the date/environment of execution, are recorded in [final validation report](../FINAL_VALIDATION_REPORT.md). Tool cleanliness does not eliminate the historical-secret action item.

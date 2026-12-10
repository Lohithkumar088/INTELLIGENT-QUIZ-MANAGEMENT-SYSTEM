# Repository audit

## Scope and baseline

The audit covered tracked application code, templates and assets, Django configuration and URL resolution, model/migration files, utility and seed scripts, requirements, deployment files, Git status, and the local SQLite schema. At baseline the project was Django 4.2.11 on the existing Python 3.9.6 virtual environment; `manage.py check` and migration consistency passed, and the repository had no tests. The deployment runtime file specified Python 3.11.8. The repository contained a tracked local SQLite file and the working tree already had user changes to the AWS guide and database plus user-created production settings and an avatar; those were preserved. The tracked default avatar remains source; local uploaded avatars and the untracked production settings file are explicitly ignored without removing their local copies.

## Findings and disposition

| Severity | Finding | Affected area | Resolution / remaining action |
|---|---|---|---|
| Critical | Provider credential was hard-coded in a tracked helper; account recovery script contained a fixed password and reassigned account state/data. | `list_gemini_models.py`, `recover_user_lohith.py` | Removed credential from source and made recovery script a safe instruction-only stub. Rotate the provider credential; if the script was used on a live account, reset the password and review account/data state. History was not rewritten. |
| High | Production defaults had a predictable secret fallback, debug enabled, and broad host policy. | `Intelligent_Quiz/settings.py` | `SECRET_KEY`, `DEBUG`, allowed hosts/origins, DB path, and provider keys are environment driven; non-debug mode requires an explicit secret. Configure exact production values. |
| High | Logout used GET; quiz mutation and feedback actions needed stronger method, CSRF, validation, or ownership boundaries. | `users/views.py`, `quizzes/views.py`, templates | State changes use POST/CSRF; submissions validate active attempt, question set and option; feedback inputs are validated and private data is owner-scoped. |
| High | Score submission accepted IDs and answers without enforcing the user's active attempt's question set and state. | `quizzes/views.py` | Submission now uses session-selected IDs, verifies ownership/category metadata, rejects invalid/duplicate sets, and prevents resubmitting completed attempts. |
| Medium | Duplicate quiz history route shadowed the intended view; some links referenced inconsistent names. | `Intelligent_Quiz/urls.py`, app URLs/templates | Removed the unreachable duplicate and retained `/quizzes/history/` through the users URL configuration. |
| Medium | Chart data was embedded with `safe`; dashboards could expose categories from other users. | `users/views.py`, user dashboard template | Uses `json_script` and scopes category filters/choices to the signed-in user. |
| Medium | Profile activity heatmap ran a count query for each day; review loaded feedback repeatedly. | `users/views.py` | Uses one grouped activity aggregation and prefetches per-user feedback. Query count was not benchmarked. |
| Medium | Several seed/demo scripts could clear or mutate records and the build hook invoked data/account scripts. | root scripts, `build.sh` | Build now only installs, collects static files and migrates. Seeding inserts missing rows; synthetic mutators require `DEBUG=True` and an explicit opt-in. |
| Medium | Django was pinned to an unsupported line; dependency list included packages without corresponding use. | `requirements.txt` | Moved to Django 5.2 LTS, tightened direct dependency ranges, and added dev tools. Runtime tested locally with Python 3.15.2; deployment runtime is Python 3.11.8. |
| Medium | Application had no automated tests or CI. | app tests, `.github/workflows/ci.yml` | Added 85 tests in the final implementation and a CI workflow; final counts are in the validation report. |
| Low | Print-based diagnostics, unused imports, duplicated logic, and an unstructured scoring path reduced maintainability. | apps and scripts | Logging, Ruff formatting/import ordering, and a small scoring service were added. |
| High | SQLite database was tracked and contained local application state. | `db.sqlite3`, `.gitignore` | Ignored SQLite files. Git index removal is staged separately at the end while preserving the local file and its baseline hash. |

## Verified implementation boundaries

- The project serves HTML through Django templates. Three application actions return JSON: feedback type, feedback text, and generated explanation. There is no DRF-based resource API or OpenAPI contract.
- OpenAI question generation/explanation code exists, with local Ollama support added; the standalone Gemini helper only lists available model names and is not connected to quiz generation.
- `dashboard` is an installed app with no independent view/route/model workflow; the learner dashboard is implemented by `users.my_quizzes_view`.
- Both legacy `Quiz`/`Question` records and generated `AIQuestion`/attempt records exist in models. The current quiz journey operates on generated AIQuestion rows.
- Django migrations remain the schema authority. No model migration was required by this refactor.

## Validation references

See [test report](testing/TEST_REPORT.md), [security audit](security/SECURITY_AUDIT.md), [database dictionary](../db/DATA_DICTIONARY.md), and [final validation report](FINAL_VALIDATION_REPORT.md).

# Non-functional requirements

| Area | Current design / verified control | Operational requirement or gap |
|---|---|---|
| Security | Django auth and CSRF middleware; environment-based secret/host settings; POST-only mutations; user ownership filters; server-side input checks. | Production must set a strong secret, `DEBUG=False`, HTTPS, exact hosts/origins, email and secure cookie policy. Historical credentials require rotation. |
| Privacy | Per-user attempts, feedback, categories, review and analytics are scoped. | Keep local DB/media out of Git and define retention/access rules for a deployed service. |
| Reliability | Transaction around answer/score persistence; question fallback and provider exceptions handled. | Add deployment monitoring, database/media backups, and provider retry/timeout policy if needed. |
| Performance | Grouped heatmap query; prefetched review feedback; paginated history. | No performance benchmark or load test was executed; other dashboard calculations still issue repeated week queries. |
| Maintainability | Django app conventions, scoring service, Ruff, automated tests and docs. | `dashboard` is currently thin; tests still need expansion for complete scenario/logic coverage. |
| Portability | `runtime.txt` specifies Python 3.11.8 and requirements are constrained. | GitHub CI uses Python 3.11. The local `venv` is Python 3.9.6 with Django 4.2.11 and should be rebuilt; see the repository QA report. |
| Accessibility | Existing templates retained and Django forms remain server-side. | A full accessibility audit was not performed; keyboard/screen-reader review remains recommended. |
| Observability | Django and quiz loggers emit structured-level operational messages without provider secret output. | Centralized production logs/alerts are not configured here. |
| Scalability | Conventional Django monolith and ORM. | Default SQLite and local media storage are suitable for local use; a deployment must assess its traffic/storage needs. |

No numeric performance, availability, or coverage target is claimed unless shown in the validation report.

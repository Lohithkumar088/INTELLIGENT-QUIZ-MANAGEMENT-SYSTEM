# Configuration

`Intelligent_Quiz/settings.py` loads a root `.env` file when present. The same variables can be supplied by the process environment. Do not commit real values.

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | generated only when `DEBUG=True`; required otherwise | Django signing and cryptographic operations |
| `DEBUG` | `True` | Django debug behavior; set false outside local development |
| `ALLOWED_HOSTS` | local hosts plus known project hosts | Comma-separated Django host allowlist; override with exact deployment hosts |
| `CSRF_TRUSTED_ORIGINS` | local origins plus known project origins | Comma-separated scheme-qualified origins; override for the deployment |
| `SECURE_SSL_REDIRECT` | false in debug; true otherwise | Redirect HTTP requests to HTTPS |
| `SESSION_COOKIE_SECURE` | follows `not DEBUG` | Send session cookies only over HTTPS |
| `CSRF_COOKIE_SECURE` | follows `not DEBUG` | Send CSRF cookies only over HTTPS |
| `SECURE_HSTS_SECONDS` | `0` in debug; `3600` otherwise | HSTS duration in seconds |
| `USE_X_FORWARDED_PROTO` | false in debug; true otherwise | Trust `X-Forwarded-Proto` from a reverse proxy that overwrites it |
| `SQLITE_PATH` | `<repository>/db.sqlite3` | Optional SQLite file path; blank uses the default |
| `OPENAI_API_KEY` | blank | Optional OpenAI client credential |
| `AI_PROVIDER` | `openai` | `openai`, `ollama`, or `offline`; controls question generation and answer explanations |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Local Ollama API endpoint |
| `OLLAMA_MODEL` | `qwen3.5:4b` | Model name installed in Ollama |
| `OLLAMA_TIMEOUT_SECONDS` | `120` | Maximum time to wait for one local Ollama response |
| `GEMINI_API_KEY` | blank | Used by the standalone model-list helper, not quiz generation |

The base settings configure SQLite, UTC, console email, filesystem media, WhiteNoise static storage, and Django's default password validators. Production HTTPS and cookie protections turn on when `DEBUG=False`; verify the host and trusted proxy configuration before deployment. No database URL parser or general production database switch is implemented.

## Production checklist

- Set `DEBUG=False`, `SECRET_KEY`, exact `ALLOWED_HOSTS`, and HTTPS origins.
- Configure a trusted HTTPS proxy, email, database, and persistent media storage. The proxy must overwrite `X-Forwarded-Proto` when `USE_X_FORWARDED_PROTO=True`.
- Keep provider credentials in the host secret store and rotate historical exposed values.
- Run `check --deploy` under the actual production settings and resolve all warnings.

# Configuration

`Intelligent_Quiz/settings.py` loads a root `.env` file when present. The same variables can be supplied by the process environment. Do not commit real values.

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | generated only when `DEBUG=True`; required otherwise | Django signing and cryptographic operations |
| `DEBUG` | `True` | Django debug behavior; set false outside local development |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Comma-separated Django host allowlist |
| `CSRF_TRUSTED_ORIGINS` | local HTTP origins | Comma-separated scheme-qualified trusted origins |
| `SQLITE_PATH` | `<repository>/db.sqlite3` | Optional SQLite file path; blank uses the default |
| `OPENAI_API_KEY` | blank | Optional OpenAI client credential |
| `AI_PROVIDER` | `openai` | `openai`, `ollama`, or `offline`; controls question generation and answer explanations |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Local Ollama API endpoint |
| `OLLAMA_MODEL` | `qwen3.5:4b` | Model name installed in Ollama |
| `OLLAMA_TIMEOUT_SECONDS` | `120` | Maximum time to wait for one local Ollama response |
| `GEMINI_API_KEY` | blank | Used by the standalone model-list helper, not quiz generation |

The project settings currently configure SQLite, UTC, console email, filesystem media, WhiteNoise static storage, and Django's default password validators. `settings_production.py` exists as an untracked user file and was left unchanged; review it separately before deciding how deployment loads it. No database URL parser or general production database switch is implemented in the tracked base settings.

## Production checklist

- Set `DEBUG=False`, `SECRET_KEY`, exact `ALLOWED_HOSTS`, and HTTPS origins.
- Configure HTTPS proxy handling, secure session/CSRF cookies, HSTS, email, database, and media storage for the host.
- Keep provider credentials in the host secret store and rotate historical exposed values.
- Run `check --deploy` under the actual production settings and resolve all warnings.

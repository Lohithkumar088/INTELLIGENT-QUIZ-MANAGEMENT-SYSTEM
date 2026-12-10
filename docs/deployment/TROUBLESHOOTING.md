# Troubleshooting

## Django will not start

- **Missing `SECRET_KEY` with debug off:** configure a high-entropy environment secret.
- **`DisallowedHost`:** add the request hostname to `ALLOWED_HOSTS` as a comma-separated value.
- **CSRF origin rejected:** include the exact scheme and host, such as `https://quiz.example`, in `CSRF_TRUSTED_ORIGINS`.
- **Missing dependency:** activate the intended virtual environment and install `requirements.txt`.

## Database issues

- Run `python manage.py showmigrations` and `python manage.py migrate --plan` before applying migrations.
- If SQLite reports a locked file, stop concurrent writers and confirm no other process uses that path.
- Check that `SQLITE_PATH` points to the intended file; an empty value uses `<repository>/db.sqlite3`.
- Back up the database before migration or restore work. Do not delete it to clear an error.

## Static or media files missing

- Run `python manage.py collectstatic --noinput` and verify WhiteNoise/web server static configuration.
- Check that `MEDIA_ROOT` is writable and that uploaded media is on persistent storage in a deployment.
- User-uploaded avatar files may exceed local size rules; the profile form rejects files above 5 MB.

## Quiz generation fails

- Check optional provider credentials and outbound connectivity in the deployment secret store.
- Confirm matching stored questions exist for the selected category/subcategory/difficulty; the service may use fallback questions.
- Inspect application logs for the exception context, never print or share provider secrets.

## Password reset email is not received

The default email backend is the console backend. Configure a production backend and sender address. In local development, inspect console output for the reset email.

## Deployment checks

Run `python manage.py check --deploy` with the actual production settings. Resolve security warnings for HTTPS, cookies, hosts, and secret handling before opening traffic.

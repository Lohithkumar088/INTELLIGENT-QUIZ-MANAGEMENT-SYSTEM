# Test execution guide

## Install test dependencies

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
```

## Run tests and coverage

```bash
python manage.py test
coverage run manage.py test
coverage report -m
coverage html
```

The Django runner provisions its own test database. No live provider credential is needed; keep provider calls mocked or on the local fallback path.

## Static and security checks

```bash
ruff check .
ruff format --check .
python manage.py check
python manage.py makemigrations --check --dry-run
bandit -r users quizzes dashboard Intelligent_Quiz
pip-audit -r requirements-dev.txt
```

`build.sh` is an operational script that collects static files and applies migrations; it is not required to run tests. Do not run test commands against a database with important records.

## Reproduce CI locally

Use Python 3.11 with the requirements above, set a non-empty temporary `SECRET_KEY`, set `DEBUG=False`, then run all commands in the workflow. The CI workflow does not deploy or access external production services.

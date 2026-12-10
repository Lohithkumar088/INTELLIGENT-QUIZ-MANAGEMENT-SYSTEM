"""Retired unsafe account-recovery script.

Account recovery must use Django's supported administrative commands. This
legacy entry point remains as a safe notice for existing deployment files.
"""

if __name__ == "__main__":
    raise SystemExit(
        "This script is disabled. Use `python manage.py changepassword <username>` "
        "for an existing account or `createsuperuser` for a new administrator."
    )

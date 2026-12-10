# Seed data

The curated question bank lives in the root `seed_questions.py` module and is loaded through `python manage.py seed_questions`. That command inserts missing items and can be rerun. It does not delete or flush existing records.

Other legacy question scripts remain in the root for their specific development/import flows; they no longer clear existing rows. Synthetic scripts that mutate account analytics or ongoing attempts require both `DEBUG=True` and `IQMS_ALLOW_DEMO_DATA_MUTATION=1`. Do not run these against real application data.

Seed data should remain fictional and contain no personal information. Automated tests create their own records and do not load real user data.

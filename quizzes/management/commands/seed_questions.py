"""Load the curated starter question set without deleting existing records."""

from django.core.management.base import BaseCommand

from seed_questions import seed_db


class Command(BaseCommand):
    help = "Add any missing curated starter questions. Safe to run more than once."

    def handle(self, *args, **options):
        created_count = seed_db()
        self.stdout.write(self.style.SUCCESS(f"Added {created_count} starter question(s)."))

import os
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings

class Command(BaseCommand):
    help = "Delete SQLite db.sqlite3 and re-run migrations."

    def add_arguments(self, parser):
        parser.add_argument("--yes", action="store_true", help="Skip confirmation prompt")

    def handle(self, *args, **options):
        db_path = settings.DATABASES["default"]["NAME"]
        if not options["yes"]:
            self.stdout.write(self.style.WARNING(f"This will delete: {db_path}"))
            confirm = input("Type YES to continue: ")
            if confirm.strip().upper() != "YES":
                self.stdout.write("Cancelled.")
                return

        for p in [db_path, f"{db_path}-journal"]:
            if os.path.exists(p):
                os.remove(p)
                self.stdout.write(self.style.SUCCESS(f"Deleted {p}"))

        call_command("makemigrations", "accounts", interactive=False)
        call_command("makemigrations", "finance", interactive=False)
        call_command("migrate", interactive=False)
        self.stdout.write(self.style.SUCCESS("✅ Database reset + migrations applied."))

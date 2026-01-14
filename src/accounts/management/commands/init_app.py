from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Run all initial setup commands"

    def handle(self, *args, **options):
        call_command("create_region")
        call_command("create_groups")
        call_command("populate_tags")

        self.stdout.write(self.style.SUCCESS("Initial setup completed"))

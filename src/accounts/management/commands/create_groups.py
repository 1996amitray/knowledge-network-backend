from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = "Create initial user groups (run once)"

    def handle(self, *args, **options):
        groups = [
            "Regional Admin",
            "consultant",
            "project lead",
            "Authority",
        ]

        for group_name in groups:
            Group.objects.create(name=group_name)

        self.stdout.write(self.style.SUCCESS("Groups created successfully"))

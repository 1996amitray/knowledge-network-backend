from django.core.management.base import BaseCommand
from accounts.models import Region


class Command(BaseCommand):
    help = "Create initial Region records (run once)"

    def handle(self, *args, **options):
        regions = [
            ("NA", "North America"),
            ("ASIA", "ASIA"),
            ("SA", "South America"),
            ("EU", "EUROPE"),
            ("AU", "AUSTRALIA"),
            ("AF", "AFRICA"),
        ]

        for value, label in regions:
            Region.objects.create(name=label)

        self.stdout.write(self.style.SUCCESS("Regions created successfully"))

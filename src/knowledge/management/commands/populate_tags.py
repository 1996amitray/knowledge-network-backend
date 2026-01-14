from django.core.management.base import BaseCommand
from knowledge.models import TagCategory, Tag

class Command(BaseCommand):
    help = "Populate initial categories and tags for KnowledgeItem"

    def handle(self, *args, **kwargs):
        # Define categories
        categories = [
            "Project / Client Context",
            "Document Type / Purpose",
            "Technical / Methodology",
            "Geography / Region",
            "Other Useful Tags"
        ]

        # Create categories
        for c in categories:
            cat_obj, created = TagCategory.objects.get_or_create(name=c)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created category: {c}"))
            else:
                self.stdout.write(f"Category already exists: {c}")

        # Define tags
        tags = {
            "Project / Client Context": [
                "logistics",
                "renewable_energy",
                "smart_manufacturing",
                "supply_chain",
                "transportation",
                "energy_transition",
                "automation",
                "IoT",
                "ERP_integration",
                "digital_transformation"
            ],
            "Document Type / Purpose": [
                "template",
                "framework",
                "report",
                "client_deliverable",
                "best_practice",
                "case_study",
                "research",
                "analysis",
                "proposal",
                "guideline"
            ],
            "Technical / Methodology": [
                "data_integration",
                "cloud_migration",
                "AI_model",
                "machine_learning",
                "process_optimization",
                "workflow_design",
                "cybersecurity",
                "system_architecture",
                "API_design",
                "microservices"
            ],
            "Geography / Region": [
                "europe",
                "asia",
                "north_america",
                "south_america",
                "global",
                "regional"
            ],
            "Other Useful Tags": [
                "high_priority",
                "confidential",
                "internal_use",
                "training",
                "onboarding",
                "template_update",
                "client_reference"
            ]
        }

        # Create tags under categories
        for cat_name, tag_list in tags.items():
            category = TagCategory.objects.get(name=cat_name)
            for t in tag_list:
                tag_obj, created = Tag.objects.get_or_create(name=t, category=category)
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Created tag: {t} (Category: {cat_name})"))
                else:
                    self.stdout.write(f"Tag already exists: {t} (Category: {cat_name})")

        self.stdout.write(self.style.SUCCESS("All categories and tags populated successfully!"))

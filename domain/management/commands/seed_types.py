"""
Management command to seed the database with all Pokémon type interactions.

Usage:
    python manage.py seed_types          # Create all TypeInteraction records
    python manage.py seed_types --clear  # Delete existing records first, then re-seed
"""

from django.core.management.base import BaseCommand

from domain.knowledge_components import generate_all_kcs
from domain.models import TypeInteraction


class Command(BaseCommand):
    help = "Seed the database with all Pokémon type interaction records (KCs)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete all existing TypeInteraction records before seeding.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            count, _ = TypeInteraction.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"Deleted {count} existing record(s)."))

        kcs = generate_all_kcs()
        created_count = 0
        skipped_count = 0

        for kc in kcs:
            _, created = TypeInteraction.objects.get_or_create(
                attacker=kc.attacker.value,
                defender=kc.defender.value,
                defaults={
                    "multiplier": kc.multiplier,
                    "category": kc.category.value,
                    "intuitiveness": kc.intuitiveness.value,
                },
            )
            if created:
                created_count += 1
            else:
                skipped_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeding complete: {created_count} created, {skipped_count} already existed."
            )
        )

        # Summary by category
        for category in ["super_effective", "not_very_effective", "no_effect"]:
            count = TypeInteraction.objects.filter(category=category).count()
            label = category.replace("_", " ").title()
            self.stdout.write(f"  {label}: {count} interactions")

        total = TypeInteraction.objects.count()
        self.stdout.write(self.style.SUCCESS(f"  Total: {total} type interactions in DB."))

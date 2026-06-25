import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from api.products.models import Product


class Command(BaseCommand):
    help = "Import products from the assignment CSV file."

    def add_arguments(self, parser):
        parser.add_argument(
            "csv_path",
            nargs="?",
            default="data/products_data.csv",
            help="Path to products_data.csv. Defaults to data/products_data.csv.",
        )
        parser.add_argument("--clear", action="store_true", help="Delete existing products before importing.")

    def handle(self, *args, **options):
        csv_path = Path(options["csv_path"])
        if not csv_path.exists():
            raise CommandError(f"CSV file not found: {csv_path}")

        if options["clear"]:
            Product.objects.all().delete()

        imported = 0
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                tags = [tag.strip() for tag in row.get("tags", "").split(",") if tag.strip()]
                Product.objects.update_or_create(
                    id=int(row["id"]),
                    defaults={
                        "product_name": row["product_name"].strip(),
                        "product_description": row["product_description"].strip(),
                        "category": row["category"].strip(),
                        "tags": tags,
                    },
                )
                imported += 1

        self.stdout.write(self.style.SUCCESS(f"Imported {imported} products."))

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("product_name", models.CharField(db_index=True, max_length=255)),
                ("product_description", models.TextField()),
                ("category", models.CharField(db_index=True, max_length=100)),
                ("tags", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["id"],
            },
        ),
        migrations.AddIndex(
            model_name="product",
            index=models.Index(fields=["category"], name="products_pr_categor_48ab88_idx"),
        ),
        migrations.AddIndex(
            model_name="product",
            index=models.Index(fields=["product_name"], name="products_pr_product_14d8cc_idx"),
        ),
    ]

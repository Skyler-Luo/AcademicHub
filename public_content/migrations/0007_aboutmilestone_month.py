from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0006_remove_aboutpage_fields_and_partner"),
    ]

    operations = [
        migrations.AddField(
            model_name="aboutmilestone",
            name="month",
            field=models.CharField(blank=True, default="", max_length=20, verbose_name="月份"),
        ),
    ]

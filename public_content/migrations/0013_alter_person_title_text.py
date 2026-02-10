from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0012_alter_person_title_choices"),
    ]

    operations = [
        migrations.AlterField(
            model_name="person",
            name="title",
            field=models.CharField(max_length=200, blank=True, default="", verbose_name="头衔/职称"),
        ),
    ]

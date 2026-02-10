from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0004_alter_patent_status_choices"),
    ]

    operations = [
        migrations.DeleteModel(
            name="TeamPage",
        ),
    ]

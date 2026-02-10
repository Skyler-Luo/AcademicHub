from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0002_person_role_degree_title_and_remove_is_alumni"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="newsitem",
            name="author",
        ),
        migrations.DeleteModel(
            name="NewsAuthor",
        ),
    ]


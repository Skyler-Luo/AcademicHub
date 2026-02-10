from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0010_alter_publication_authors_text"),
    ]

    operations = [
        migrations.AddField(
            model_name="person",
            name="bio",
            field=models.TextField(blank=True, default="", verbose_name="个人简介"),
        ),
        migrations.AddField(
            model_name="person",
            name="homepage",
            field=models.URLField(blank=True, default="", verbose_name="个人主页"),
        ),
    ]

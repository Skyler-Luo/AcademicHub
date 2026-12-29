from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("articles", "0015_article_word_count"),
    ]

    operations = [
        migrations.AlterField(
            model_name="article",
            name="summary",
            field=models.CharField(blank=True, max_length=200, verbose_name="摘要"),
        ),
    ]

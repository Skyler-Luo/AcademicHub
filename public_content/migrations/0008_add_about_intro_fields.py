from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0007_aboutmilestone_month"),
    ]

    operations = [
        migrations.AddField(
            model_name="aboutpage",
            name="intro_title",
            field=models.CharField(blank=True, default="", max_length=200, verbose_name="简介标题"),
        ),
        migrations.AddField(
            model_name="aboutpage",
            name="intro_paragraphs",
            field=models.JSONField(blank=True, default=list, verbose_name="简介段落"),
        ),
        migrations.AddField(
            model_name="aboutpage",
            name="intro_image",
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to="public/about/%Y/%m/%d/",
                verbose_name="简介图片",
            ),
        ),
    ]

from django.db import migrations, models
import json


def normalize_intro_paragraphs(apps, schema_editor):
    AboutPage = apps.get_model("public_content", "AboutPage")
    for page in AboutPage.objects.all():
        value = page.intro_paragraphs
        if value is None:
            text = ""
        elif isinstance(value, list):
            text = "\n".join([str(item).strip() for item in value if str(item).strip()])
        elif isinstance(value, str):
            try:
                parsed = json.loads(value)
            except Exception:
                text = value.strip()
            else:
                if isinstance(parsed, list):
                    text = "\n".join([str(item).strip() for item in parsed if str(item).strip()])
                elif isinstance(parsed, str):
                    text = parsed.strip()
                else:
                    text = value.strip()
        else:
            text = str(value).strip()
        if page.intro_paragraphs != text:
            page.intro_paragraphs = text
            page.save(update_fields=["intro_paragraphs"])


def restore_intro_paragraphs(apps, schema_editor):
    AboutPage = apps.get_model("public_content", "AboutPage")
    for page in AboutPage.objects.all():
        value = page.intro_paragraphs
        if value is None:
            paragraphs = []
        elif isinstance(value, list):
            paragraphs = value
        else:
            paragraphs = [line.strip() for line in str(value).splitlines() if line.strip()]
        if page.intro_paragraphs != paragraphs:
            page.intro_paragraphs = paragraphs
            page.save(update_fields=["intro_paragraphs"])


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0008_add_about_intro_fields"),
    ]

    operations = [
        migrations.AlterField(
            model_name="aboutpage",
            name="intro_paragraphs",
            field=models.TextField(blank=True, default="", verbose_name="简介文本"),
        ),
        migrations.RunPython(normalize_intro_paragraphs, restore_intro_paragraphs),
    ]

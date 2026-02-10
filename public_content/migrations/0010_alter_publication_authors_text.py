from django.db import migrations, models
import json


def normalize_publication_authors(apps, schema_editor):
    Publication = apps.get_model("public_content", "Publication")
    for publication in Publication.objects.all():
        value = publication.authors
        if value is None:
            text = ""
        elif isinstance(value, list):
            text = ", ".join([_author_to_text(item) for item in value if _author_to_text(item)])
        elif isinstance(value, dict):
            text = _author_to_text(value)
        elif isinstance(value, str):
            try:
                parsed = json.loads(value)
            except Exception:
                text = value.strip()
            else:
                if isinstance(parsed, list):
                    text = ", ".join([_author_to_text(item) for item in parsed if _author_to_text(item)])
                elif isinstance(parsed, dict):
                    text = _author_to_text(parsed)
                elif isinstance(parsed, str):
                    text = parsed.strip()
                else:
                    text = value.strip()
        else:
            text = str(value).strip()
        if publication.authors != text:
            publication.authors = text
            publication.save(update_fields=["authors"])


def _author_to_text(item):
    if isinstance(item, dict):
        value = item.get("name") or item.get("text") or item.get("value")
        return str(value).strip() if value is not None else ""
    if item is None:
        return ""
    return str(item).strip()


def restore_publication_authors(apps, schema_editor):
    Publication = apps.get_model("public_content", "Publication")
    for publication in Publication.objects.all():
        value = publication.authors
        if value is None:
            authors = []
        elif isinstance(value, list):
            authors = value
        else:
            text = str(value)
            authors = [x.strip() for x in text.split(",") if x.strip()]
        if publication.authors != authors:
            publication.authors = authors
            publication.save(update_fields=["authors"])


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0009_alter_aboutpage_intro_paragraphs_text"),
    ]

    operations = [
        migrations.AlterField(
            model_name="publication",
            name="authors",
            field=models.TextField(blank=True, default="", verbose_name="作者"),
        ),
        migrations.RunPython(normalize_publication_authors, restore_publication_authors),
    ]

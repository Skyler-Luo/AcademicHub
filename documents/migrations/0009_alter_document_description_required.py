from django.db import migrations, models


def populate_description(apps, schema_editor):
    Document = apps.get_model("documents", "Document")
    Document.objects.filter(description__isnull=True).update(description="暂无描述")
    Document.objects.filter(description="").update(description="暂无描述")


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0008_alter_document_file"),
    ]

    operations = [
        migrations.RunPython(populate_description, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="document",
            name="description",
            field=models.TextField(blank=False, null=False, verbose_name="文件描述"),
        ),
    ]

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "0009_alter_document_description_required"),
    ]

    operations = [
        migrations.AlterField(
            model_name="document",
            name="file_type",
            field=models.CharField(
                blank=True, max_length=127, null=True, verbose_name="文件类型"
            ),
        ),
    ]

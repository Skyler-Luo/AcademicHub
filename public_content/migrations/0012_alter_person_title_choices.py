from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0011_add_person_bio_homepage"),
    ]

    operations = [
        migrations.AlterField(
            model_name="person",
            name="title",
            field=models.CharField(
                max_length=200,
                blank=True,
                default="",
                choices=[
                    ("讲师", "讲师"),
                    ("副教授", "副教授"),
                    ("教授", "教授"),
                    ("实验室成员", "实验室成员"),
                    ("社团成员", "社团成员"),
                    ("优秀校友", "优秀校友"),
                ],
                verbose_name="头衔/职称",
            ),
        ),
    ]

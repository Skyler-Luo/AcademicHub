from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0003_remove_news_author"),
    ]

    operations = [
        migrations.AlterField(
            model_name="patent",
            name="status",
            field=models.CharField(
                blank=True,
                choices=[
                    ("申请中", "申请中"),
                    ("已公开", "已公开"),
                    ("审查中", "审查中"),
                    ("已授权", "已授权"),
                    ("已驳回", "已驳回"),
                    ("已失效", "已失效"),
                ],
                db_index=True,
                default="",
                max_length=50,
                verbose_name="状态",
            ),
        ),
    ]


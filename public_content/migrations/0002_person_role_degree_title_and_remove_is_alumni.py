from django.db import migrations, models


def migrate_person_roles_and_degrees(apps, schema_editor):
    Person = apps.get_model("public_content", "Person")
    allowed_titles = {"讲师", "副教授", "教授", "实验室成员", "社团成员"}

    for p in Person.objects.all().iterator():
        role = (p.role or "").strip()
        degree_type = (p.degree_type or "").strip()
        title = (p.title or "").strip()

        if title and title not in allowed_titles:
            lowered = title.lower()
            if "副教授" in title or "associate" in lowered:
                p.title = "副教授"
            elif "教授" in title or "professor" in lowered or "director" in lowered:
                p.title = "教授"
            elif "讲师" in title or "assistant" in lowered or "lecturer" in lowered:
                p.title = "讲师"
            elif "社团" in title or "club" in lowered:
                p.title = "社团成员"
            else:
                p.title = "实验室成员"

        is_alumni = getattr(p, "is_alumni", False)
        if is_alumni:
            p.role = "alumni"
            p.degree_type = ""
            p.save(update_fields=["title", "role", "degree_type"])
            continue

        if role == "mentor":
            p.role = "mentor"
            p.degree_type = ""
            p.save(update_fields=["title", "role", "degree_type"])
            continue

        if role == "alumni":
            p.role = "alumni"
            p.degree_type = ""
            p.save(update_fields=["title", "role", "degree_type"])
            continue

        if role in ("phd", "master", "undergraduate"):
            p.role = "student"
            p.degree_type = degree_type or role
            p.save(update_fields=["title", "role", "degree_type"])
            continue

        if degree_type in ("phd", "master", "undergraduate"):
            p.role = "student"
            p.save(update_fields=["title", "role"])
            continue

        if role:
            p.role = "student"
            p.save(update_fields=["title", "role"])


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(migrate_person_roles_and_degrees, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="person",
            name="role",
            field=models.CharField(
                blank=True,
                choices=[("mentor", "导师"), ("student", "学生"), ("alumni", "校友")],
                db_index=True,
                default="",
                max_length=30,
                verbose_name="角色",
            ),
        ),
        migrations.AlterField(
            model_name="person",
            name="degree_type",
            field=models.CharField(
                blank=True,
                choices=[("undergraduate", "本科"), ("master", "硕士"), ("phd", "博士")],
                db_index=True,
                default="",
                max_length=30,
                verbose_name="学位类型",
            ),
        ),
        migrations.AlterField(
            model_name="person",
            name="title",
            field=models.CharField(
                blank=True,
                choices=[
                    ("讲师", "讲师"),
                    ("副教授", "副教授"),
                    ("教授", "教授"),
                    ("实验室成员", "实验室成员"),
                    ("社团成员", "社团成员"),
                ],
                default="",
                max_length=200,
                verbose_name="头衔/职称",
            ),
        ),
        migrations.RemoveIndex(
            model_name="person",
            name="public_cont_locale_0e33d7_idx",
        ),
        migrations.RemoveField(
            model_name="person",
            name="is_alumni",
        ),
        migrations.AddIndex(
            model_name="person",
            index=models.Index(fields=["locale", "role", "degree_type"], name="public_cont_loc_role_deg_idx"),
        ),
    ]

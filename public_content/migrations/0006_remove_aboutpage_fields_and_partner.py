from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("public_content", "0005_remove_teampage"),
    ]

    operations = [
        migrations.RemoveField(model_name="aboutpage", name="contact_address_line1"),
        migrations.RemoveField(model_name="aboutpage", name="contact_address_line2"),
        migrations.RemoveField(model_name="aboutpage", name="contact_address_title"),
        migrations.RemoveField(model_name="aboutpage", name="contact_button"),
        migrations.RemoveField(model_name="aboutpage", name="contact_description"),
        migrations.RemoveField(model_name="aboutpage", name="contact_email"),
        migrations.RemoveField(model_name="aboutpage", name="contact_email_title"),
        migrations.RemoveField(model_name="aboutpage", name="contact_phone"),
        migrations.RemoveField(model_name="aboutpage", name="contact_phone_title"),
        migrations.RemoveField(model_name="aboutpage", name="contact_title"),
        migrations.RemoveField(model_name="aboutpage", name="facilities_description"),
        migrations.RemoveField(model_name="aboutpage", name="header_description"),
        migrations.RemoveField(model_name="aboutpage", name="header_image"),
        migrations.RemoveField(model_name="aboutpage", name="header_title"),
        migrations.RemoveField(model_name="aboutpage", name="intro_image"),
        migrations.RemoveField(model_name="aboutpage", name="intro_paragraphs"),
        migrations.RemoveField(model_name="aboutpage", name="intro_title"),
        migrations.RemoveField(model_name="aboutpage", name="mission_description"),
        migrations.RemoveField(model_name="aboutpage", name="mission_title"),
        migrations.RemoveField(model_name="aboutpage", name="partners_description"),
        migrations.RemoveField(model_name="aboutpage", name="vision_description"),
        migrations.RemoveField(model_name="aboutpage", name="vision_title"),
        migrations.DeleteModel(name="AboutPartner"),
    ]

from django.apps import AppConfig


class ArticlesConfig(AppConfig):
    """文章应用配置类"""
    default_auto_field = "django.db.models.BigAutoField"
    name = "articles"
    verbose_name = "文章"

from django.apps import AppConfig


class DocumentsConfig(AppConfig):
    """文档应用配置类"""
    default_auto_field = "django.db.models.BigAutoField"
    name = "documents"
    verbose_name = "文档"

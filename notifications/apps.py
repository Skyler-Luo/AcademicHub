from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    """通知应用配置"""
    name = 'notifications'
    verbose_name = "通知"

    def ready(self):
        import notifications.signals  # 导入信号模块

"""搜索和统计模块 URL 配置"""
from django.urls import path

from search.views import GlobalSearchView, DashboardView, AnalyticsView

urlpatterns = [
    path('', GlobalSearchView.as_view(), name='global-search'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('analytics/', AnalyticsView.as_view(), name='analytics'),
]

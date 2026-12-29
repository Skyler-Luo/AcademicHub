'''
Author: 宇翊
Date: 2026-01-27 19:45:40
LastEditors: 宇翊
LastEditTime: 2026-01-27 20:44:43
Description: 

Copyright (c) 2026 by 宇翊, All Rights Reserved. 
'''
from django.urls import path
from .views import (
    AboutView,
    HomeView,
    NewsListView,
    NewsDetailView,
    NewsViewIncrementView,
    PeopleListView,
    PublicationsListView,
    ProjectsListView,
    PatentsListView,
)

urlpatterns = [
    path("about/", AboutView.as_view(), name="public-about"),
    path("home/", HomeView.as_view(), name="public-home"),
    path("news-items/", NewsListView.as_view(), name="public-news-list"),
    path("news-items/<int:pk>/", NewsDetailView.as_view(), name="public-news-detail"),
    path("news-items/<int:pk>/view/", NewsViewIncrementView.as_view(), name="public-news-view-increment"),
    path("people/", PeopleListView.as_view(), name="public-people-list"),
    path("publications/", PublicationsListView.as_view(), name="public-publications-list"),
    path("projects/", ProjectsListView.as_view(), name="public-projects-list"),
    path("patents/", PatentsListView.as_view(), name="public-patents-list"),
]

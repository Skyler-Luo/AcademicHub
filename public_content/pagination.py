'''
Author: 宇翊
Date: 2026-01-27 20:10:05
LastEditors: 宇翊
LastEditTime: 2026-01-27 20:10:39
Description: 

Copyright (c) 2026 by 宇翊, All Rights Reserved. 
'''
from rest_framework.pagination import PageNumberPagination


class PublicPageNumberPagination(PageNumberPagination):
    page_size_query_param = "page_size"
    max_page_size = 500

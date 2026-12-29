from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """保留默认页大小，允许客户端按需指定每页条数。"""

    page_size_query_param = 'page_size'
    max_page_size = 100

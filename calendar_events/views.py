"""日程事件视图"""
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated

from .models import Event, EventType
from .permissions import IsAdminOrReadOnly
from .serializers import EventSerializer, EventCreateSerializer, EventTypeSerializer, EventRangeSerializer


class EventTypeViewSet(viewsets.ModelViewSet):
    """事件类型视图集
    
    管理员可进行 CRUD 操作，普通用户只读
    """
    queryset = EventType.objects.all()
    serializer_class = EventTypeSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['sort_order', 'created_at']
    ordering = ['sort_order', 'id']
    pagination_class = None  # 事件类型不分页
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminOrReadOnly()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """默认只返回启用的类型，管理员可查看全部"""
        queryset = EventType.objects.all()
        user = self.request.user
        if not (user.is_staff or user.is_superuser or user.role == 'admin'):
            queryset = queryset.filter(is_active=True)
        return queryset


class EventViewSet(viewsets.ModelViewSet):
    """日程事件视图集
    
    支持日期范围筛选：
    - start_date: 开始日期 (YYYY-MM-DD)
    - end_date: 结束日期 (YYYY-MM-DD)
    """
    queryset = Event.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['event_type', 'creator']
    search_fields = ['title', 'description', 'location']
    ordering_fields = ['start_time', 'created_at']
    ordering = ['start_time', 'pk']
    
    def get_permissions(self):
        """根据操作类型返回权限"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminOrReadOnly()]
        return [IsAuthenticated()]
    
    def get_serializer_class(self):
        """根据操作类型返回序列化器"""
        if self.action in ['create', 'update', 'partial_update']:
            return EventCreateSerializer
        return EventSerializer
    
    def get_queryset(self):
        """支持日期范围筛选"""
        queryset = Event.objects.select_related('creator', 'event_type')
        dates = EventRangeSerializer(data=self.request.query_params)
        dates.is_valid(raise_exception=True)
        start_date = dates.validated_data.get('start_date')
        end_date = dates.validated_data.get('end_date')
        
        if start_date:
            lower_bound = Q(start_time__date__gte=start_date)
            if dates.validated_data['overlap']:
                lower_bound |= Q(end_time__date__gte=start_date)
            queryset = queryset.filter(lower_bound)
        if end_date:
            queryset = queryset.filter(start_time__date__lte=end_date)
        
        return queryset
    
    def perform_create(self, serializer):
        """创建事件时自动设置创建者"""
        serializer.save(creator=self.request.user)

"""日程事件序列化器"""
from rest_framework import serializers

from accounts.serializers import UserSerializer
from .models import Event, EventType


class EventTypeSerializer(serializers.ModelSerializer):
    """事件类型序列化器"""
    
    class Meta:
        model = EventType
        fields = ['id', 'name', 'slug', 'color', 'description', 'is_active', 'sort_order', 'created_at']
        read_only_fields = ['id', 'created_at']


class EventTypeSimpleSerializer(serializers.ModelSerializer):
    """事件类型简化序列化器 - 用于嵌套"""
    
    class Meta:
        model = EventType
        fields = ['id', 'name', 'slug', 'color']


class EventSerializer(serializers.ModelSerializer):
    """日程事件序列化器"""
    creator = UserSerializer(read_only=True)
    event_type = EventTypeSimpleSerializer(read_only=True)
    event_type_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'event_type', 'event_type_id',
            'start_time', 'end_time', 'location', 'creator',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class EventCreateSerializer(EventSerializer):
    """日程事件创建序列化器"""
    event_type_id = serializers.PrimaryKeyRelatedField(
        source='event_type', queryset=EventType.objects.all(), required=False, allow_null=True,
        pk_field=serializers.IntegerField(min_value=1, max_value=2**63 - 1),
    )

    def validate_event_type_id(self, value):
        # 历史事件可保留已停用的类型，禁止新关联。
        if value and not value.is_active and value.pk != getattr(self.instance, 'event_type_id', None):
            raise serializers.ValidationError('该事件类型已停用，请重新选择。')
        return value

    def validate(self, attrs):
        start = attrs.get('start_time', getattr(self.instance, 'start_time', None))
        end = attrs.get('end_time', getattr(self.instance, 'end_time', None))
        if start and end and end < start:
            raise serializers.ValidationError({'end_time': '结束时间不能早于开始时间'})
        return attrs

    def update(self, instance, validated_data):
        if 'start_time' in validated_data and validated_data['start_time'] != instance.start_time:
            instance.upcoming_notified_at = None
        return super().update(instance, validated_data)


class EventRangeSerializer(serializers.Serializer):
    overlap = serializers.BooleanField(default=False)
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)

    def validate(self, attrs):
        if 'start_date' in attrs and 'end_date' in attrs and attrs['end_date'] < attrs['start_date']:
            raise serializers.ValidationError({'end_date': '结束日期不能早于开始日期'})
        return attrs

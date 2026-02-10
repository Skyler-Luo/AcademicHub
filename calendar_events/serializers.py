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


class EventCreateSerializer(serializers.ModelSerializer):
    """日程事件创建序列化器"""
    event_type_id = serializers.IntegerField(required=False, allow_null=True)
    
    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'event_type_id',
            'start_time', 'end_time', 'location'
        ]
        read_only_fields = ['id']
    
    def create(self, validated_data):
        event_type_id = validated_data.pop('event_type_id', None)
        if event_type_id:
            validated_data['event_type_id'] = event_type_id
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        event_type_id = validated_data.pop('event_type_id', None)
        if event_type_id is not None:
            instance.event_type_id = event_type_id
        return super().update(instance, validated_data)

import time
import sys
from django.conf import settings
from django.http import HttpResponseForbidden
from django.core.cache import cache
import re

class AntiCrawlerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.config = getattr(settings, 'CRAWLER_DETECTION', {})
        self.enabled = self.config.get('ENABLED', True)
        self.user_agent_blacklist = self.config.get('USER_AGENT_BLACKLIST', [])
        self.ip_blacklist = self.config.get('IP_BLACKLIST', [])
        self.request_timeout = self.config.get('REQUEST_TIMEOUT', 30)
        # 不需要检查的路径
        self.exempt_paths = [
            '/api/accounts/captcha/new/',
            '/api/accounts/captcha/image/',
        ]

    def __call__(self, request):
        # 在测试环境下禁用速率限制
        if 'test' in sys.argv or getattr(settings, 'TESTING', False):
            return self.get_response(request)
        
        if not self.enabled:
            return self.get_response(request)

        # 检查是否是豁免路径
        if any(request.path.startswith(path) for path in self.exempt_paths):
            return self.get_response(request)

        # 检查IP黑名单
        client_ip = self.get_client_ip(request)
        if client_ip in self.ip_blacklist:
            return HttpResponseForbidden('IP已被封禁')

        # 检查User-Agent
        user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
        if any(bot in user_agent for bot in self.user_agent_blacklist):
            return HttpResponseForbidden('检测到爬虫行为')

        # 检查请求频率
        if not self.check_rate_limit(request):
            return HttpResponseForbidden('请求过于频繁')

        # 检查请求超时
        if not self.check_request_timeout(request):
            return HttpResponseForbidden('请求超时')

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def check_rate_limit(self, request):
        client_ip = self.get_client_ip(request)
        cache_key = f'rate_limit_{client_ip}'
        current_time = time.time()
        
        # 获取该IP的请求记录
        request_history = cache.get(cache_key, [])
        
        # 清理过期的请求记录（1小时前的）
        request_history = [t for t in request_history if current_time - t < 3600]
        
        # 检查是否超过限制
        if len(request_history) >= 100:  # 每小时最多100次请求
            return False
            
        # 添加新的请求记录
        request_history.append(current_time)
        cache.set(cache_key, request_history, 3600)  # 缓存1小时
        return True

    def check_request_timeout(self, request):
        # 这里可以添加更复杂的超时检测逻辑
        return True 
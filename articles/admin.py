from django import forms
from django.contrib import admin
from mdeditor.widgets import MDEditorWidget
from markdownx.models import MarkdownxField

from .models import Article, Category, Tag, CoverImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """文章分类管理"""
    list_display = ['id', 'title', 'created_at']
    search_fields = ['title']
    ordering = ['-created_at']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """文章标签管理"""
    list_display = ['id', 'text']
    search_fields = ['text']


@admin.register(CoverImage)
class CoverImageAdmin(admin.ModelAdmin):
    """文章封面图管理"""
    list_display = ['id', 'content', 'uploaded_at']
    ordering = ['-uploaded_at']


class ArticleAdminForm(forms.ModelForm):
    body = forms.CharField(widget=MDEditorWidget, required=False)

    class Meta:
        model = Article
        fields = "__all__"


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """文章管理"""
    list_display = ['id', 'title', 'author', 'category', 'status', 'published_at', 'view_count', 'like_count']
    list_filter = ['status', 'category', 'tags']
    search_fields = ['title', 'author__username', 'category__title']
    ordering = ['-published_at', '-created_at']
    # prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['view_count', 'like_count', 'published_at']
    editable = ('status',)
    list_display_links = ('title',)  # 使标题成为可点击的链接
    form = ArticleAdminForm
    formfield_overrides = {
        MarkdownxField: {"widget": MDEditorWidget},
    }

    def get_queryset(self, request):
        """优化 queryset 以防止 N+1 查询"""
        return super().get_queryset(request).select_related('author', 'category')

    class Media:
        css = {
            'all': ('css/default.css',)
        }

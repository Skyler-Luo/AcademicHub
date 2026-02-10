from django import forms
from django.contrib import admin
from django.db import models
from mdeditor.widgets import MDEditorWidget
from .models import (
    NewsCategory,
    NewsItem,
    Person,
    Publication,
    Project,
    Patent,
    AboutPage,
    AboutMilestone,
    AboutFacility,
    HomePage,
    HomeSlide,
    ResearchDirection,
)


@admin.register(NewsCategory)
class NewsCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "updated_at"]
    search_fields = ["name", "slug"]
    ordering = ["name", "id"]
    exclude = ["locale", "is_published"]

@admin.register(NewsItem)
class NewsItemAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "published_at", "views"]
    list_filter = ["category"]
    search_fields = ["title", "summary", "content"]
    ordering = ["-published_at", "-id"]
    exclude = ["locale", "is_published"]
    formfield_overrides = {
        models.TextField: {"widget": MDEditorWidget},
    }


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["name", "title", "role", "degree_type", "featured_home", "order"]
    list_filter = ["role", "degree_type", "featured_home"]
    search_fields = ["name", "title", "research", "bio", "email", "company", "homepage"]
    list_editable = ["featured_home", "order"]
    ordering = ["order", "id"]
    exclude = ["locale", "is_published"]
    form = type(
        "PersonAdminForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": Person,
                    "fields": "__all__",
                    "widgets": {
                        "research": forms.Textarea(attrs={"rows": 3}),
                        "bio": MDEditorWidget,
                    },
                },
            )
        },
    )


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ["title", "journal", "year", "updated_at"]
    list_filter = ["year"]
    search_fields = ["title", "journal", "abstract"]
    ordering = ["-year", "-id"]
    exclude = ["locale", "is_published"]
    form = type(
        "PublicationAdminForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": Publication,
                    "fields": "__all__",
                    "widgets": {
                        "authors": forms.Textarea(attrs={"rows": 3}),
                        "abstract": MDEditorWidget,
                    },
                },
            )
        },
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "start_date", "featured", "updated_at"]
    list_filter = ["featured", "status"]
    search_fields = ["title", "description"]
    list_editable = ["featured"]
    ordering = ["-start_date", "-id"]
    exclude = ["locale", "is_published"]
    form = type(
        "ProjectAdminForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": Project,
                    "fields": "__all__",
                    "widgets": {
                        "members": forms.Textarea(attrs={"rows": 3}),
                        "description": MDEditorWidget,
                    },
                },
            )
        },
    )


@admin.register(Patent)
class PatentAdmin(admin.ModelAdmin):
    list_display = ["title", "patent_number", "application_date", "status"]
    list_filter = ["status"]
    search_fields = ["title", "patent_number", "status"]
    ordering = ["-application_date", "-id"]
    exclude = ["locale", "is_published"]


class AboutMilestoneInline(admin.TabularInline):
    model = AboutMilestone
    extra = 0
    fields = ["order", "year", "month", "title", "description", "image"]
    ordering = ["order", "id"]
    form = type(
        "AboutMilestoneInlineForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": AboutMilestone,
                    "fields": "__all__",
                    "widgets": {"description": forms.Textarea(attrs={"rows": 3})},
                },
            )
        },
    )


class AboutFacilityInline(admin.TabularInline):
    model = AboutFacility
    extra = 0
    fields = ["order", "title", "description", "image"]
    ordering = ["order", "id"]
    form = type(
        "AboutFacilityInlineForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": AboutFacility,
                    "fields": "__all__",
                    "widgets": {"description": forms.Textarea(attrs={"rows": 3})},
                },
            )
        },
    )


class AboutPageAdminForm(forms.ModelForm):
    intro_paragraphs = forms.CharField(label="简介文本", required=False, widget=MDEditorWidget)

    class Meta:
        model = AboutPage
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        paragraphs = self.instance.intro_paragraphs if self.instance else ""
        if isinstance(paragraphs, list):
            paragraphs = "\n".join([str(item) for item in paragraphs if item])
        self.fields["intro_paragraphs"].initial = paragraphs

    def clean_intro_paragraphs(self):
        value = self.cleaned_data.get("intro_paragraphs", "")
        if isinstance(value, list):
            value = "\n".join([str(item) for item in value if item])
        return value.rstrip()


@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    form = AboutPageAdminForm
    list_display = ["updated_at"]
    ordering = ["id"]
    inlines = [AboutMilestoneInline, AboutFacilityInline]
    exclude = ["locale", "is_published"]


class HomeSlideInline(admin.TabularInline):
    model = HomeSlide
    extra = 0
    fields = ["order", "title", "description", "image", "link"]
    ordering = ["order", "id"]
    form = type(
        "HomeSlideInlineForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": HomeSlide,
                    "fields": "__all__",
                    "widgets": {"description": forms.Textarea(attrs={"rows": 3})},
                },
            )
        },
    )


class ResearchDirectionInline(admin.TabularInline):
    model = ResearchDirection
    extra = 0
    fields = ["order", "title", "description", "image", "icon", "projects_count"]
    ordering = ["order", "id"]
    form = type(
        "ResearchDirectionInlineForm",
        (forms.ModelForm,),
        {
            "Meta": type(
                "Meta",
                (),
                {
                    "model": ResearchDirection,
                    "fields": "__all__",
                    "widgets": {"description": forms.Textarea(attrs={"rows": 3})},
                },
            )
        },
    )


@admin.register(HomePage)
class HomePageAdmin(admin.ModelAdmin):
    list_display = ["updated_at"]
    ordering = ["id"]
    filter_horizontal = ["featured_projects"]
    inlines = [HomeSlideInline, ResearchDirectionInline]
    exclude = ["locale", "is_published"]

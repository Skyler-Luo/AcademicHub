from django.utils import timezone
from rest_framework import serializers
import re
from .models import (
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


class NewsItemPublicSerializer(serializers.ModelSerializer):
    category = serializers.SerializerMethodField()
    date = serializers.SerializerMethodField()
    coverImage = serializers.SerializerMethodField()

    class Meta:
        model = NewsItem
        fields = [
            "id",
            "locale",
            "title",
            "category",
            "date",
            "summary",
            "content",
            "views",
            "coverImage",
        ]

    def get_category(self, obj):
        return obj.category.name if obj.category else ""

    def get_date(self, obj):
        if not obj.published_at:
            return ""
        return timezone.localdate(obj.published_at).isoformat()

    def get_coverImage(self, obj):
        return obj.cover.url if obj.cover else ""


class PersonPublicSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()
    publications = serializers.IntegerField(source="publications_count")
    degreeType = serializers.CharField(source="degree_type")
    featuredHome = serializers.BooleanField(source="featured_home")

    class Meta:
        model = Person
        fields = [
            "id",
            "name",
            "title",
            "avatar",
            "research",
            "bio",
            "publications",
            "email",
            "company",
            "homepage",
            "role",
            "degreeType",
            "order",
            "featuredHome",
        ]

    def get_avatar(self, obj):
        return obj.avatar.url if obj.avatar else ""


class PublicationPublicSerializer(serializers.ModelSerializer):
    authors = serializers.SerializerMethodField()
    pdfLink = serializers.SerializerMethodField()
    doiLink = serializers.CharField(source="doi_link")
    codeLink = serializers.CharField(source="code_link")

    class Meta:
        model = Publication
        fields = [
            "id",
            "title",
            "authors",
            "journal",
            "year",
            "abstract",
            "pdfLink",
            "doiLink",
            "codeLink",
        ]

    def get_authors(self, obj):
        if isinstance(obj.authors, list):
            return ", ".join([x.get("name") if isinstance(x, dict) else str(x) for x in obj.authors])
        if isinstance(obj.authors, str):
            return obj.authors
        return ""

    def get_pdfLink(self, obj):
        if obj.pdf:
            return obj.pdf.url
        return obj.pdf_link or ""


class ProjectPublicSerializer(serializers.ModelSerializer):
    startDate = serializers.SerializerMethodField()
    endDate = serializers.SerializerMethodField()
    members = serializers.SerializerMethodField()
    websiteLink = serializers.CharField(source="website_link")
    codeLink = serializers.CharField(source="code_link")
    image = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "title",
            "status",
            "startDate",
            "endDate",
            "description",
            "members",
            "websiteLink",
            "codeLink",
            "image",
            "featured",
        ]

    def get_startDate(self, obj):
        return obj.start_date.isoformat() if obj.start_date else ""

    def get_endDate(self, obj):
        return obj.end_date.isoformat() if obj.end_date else ""

    def get_members(self, obj):
        return obj.members or ""

    def get_image(self, obj):
        return obj.cover.url if obj.cover else ""


class PatentPublicSerializer(serializers.ModelSerializer):
    inventors = serializers.SerializerMethodField()
    patentNumber = serializers.CharField(source="patent_number")
    applicationDate = serializers.SerializerMethodField()
    grantDate = serializers.SerializerMethodField()

    class Meta:
        model = Patent
        fields = [
            "id",
            "title",
            "inventors",
            "patentNumber",
            "applicationDate",
            "grantDate",
            "status",
        ]

    def get_inventors(self, obj):
        if isinstance(obj.inventors, list):
            return ", ".join([str(x) for x in obj.inventors])
        if isinstance(obj.inventors, str):
            return obj.inventors
        return ""

    def get_applicationDate(self, obj):
        return obj.application_date.isoformat() if obj.application_date else ""

    def get_grantDate(self, obj):
        return obj.grant_date.isoformat() if obj.grant_date else ""


class AboutMilestoneSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = AboutMilestone
        fields = ["year", "month", "title", "description", "image"]

    def get_image(self, obj):
        return obj.image.url if obj.image else ""


class AboutFacilitySerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = AboutFacility
        fields = ["title", "description", "image"]

    def get_image(self, obj):
        return obj.image.url if obj.image else ""


class AboutPagePublicSerializer(serializers.ModelSerializer):
    milestones = AboutMilestoneSerializer(many=True, read_only=True)
    facilities = AboutFacilitySerializer(many=True, read_only=True)
    intro = serializers.SerializerMethodField()

    class Meta:
        model = AboutPage
        fields = [
            "intro",
            "milestones",
            "facilities",
        ]

    def get_intro(self, obj):
        paragraphs = obj.intro_paragraphs or ""
        if isinstance(paragraphs, list):
            paragraphs = "\n".join([str(item) for item in paragraphs if item])
        # 去除每行开头的缩进（包含半角空格和全角空格），保留换行
        lines = str(paragraphs).splitlines()
        normalized_lines = [re.sub(r'^[\s\u3000]+', '', line) for line in lines]
        paragraphs = "\n".join(normalized_lines)
        return {
            "title": obj.intro_title or "",
            "paragraphs": paragraphs,
            "image": obj.intro_image.url if obj.intro_image else "",
        }


class HomeSlideSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = HomeSlide
        fields = ["id", "title", "description", "image", "link"]

    def get_image(self, obj):
        return obj.image.url if obj.image else ""


class ResearchDirectionSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()
    projects = serializers.IntegerField(source="projects_count")

    class Meta:
        model = ResearchDirection
        fields = ["id", "title", "description", "image", "icon", "projects"]

    def get_image(self, obj):
        return obj.image.url if obj.image else ""


class HomePagePublicSerializer(serializers.ModelSerializer):
    slides = HomeSlideSerializer(many=True, read_only=True)
    directions = ResearchDirectionSerializer(source="research_directions", many=True, read_only=True)
    featuredProjects = ProjectPublicSerializer(source="featured_projects", many=True, read_only=True)

    class Meta:
        model = HomePage
        fields = ["slides", "directions", "featuredProjects"]

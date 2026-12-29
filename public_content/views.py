from django.db.models import Q, F
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import NewsItem, Person, Publication, Project, Patent, AboutPage, HomePage
from .pagination import PublicPageNumberPagination
from .serializers import (
    NewsItemPublicSerializer,
    PersonPublicSerializer,
    PublicationPublicSerializer,
    ProjectPublicSerializer,
    PatentPublicSerializer,
    AboutPagePublicSerializer,
    HomePagePublicSerializer,
)


def _get_locale(request, default="zh-Hans"):
    return request.query_params.get("locale") or default


class NewsListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = NewsItemPublicSerializer
    pagination_class = PublicPageNumberPagination

    def get_queryset(self):
        locale = _get_locale(self.request)
        qs = NewsItem.objects.select_related("category").filter(locale=locale, is_published=True)

        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category__name=category)

        year = self.request.query_params.get("year")
        if year and year.isdigit():
            qs = qs.filter(published_at__year=int(year))

        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(content__icontains=q))

        return qs.order_by("-published_at", "-id")


class NewsDetailView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = NewsItemPublicSerializer
    queryset = NewsItem.objects.select_related('category').filter(is_published=True)


class NewsViewIncrementView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk: int):
        locale = _get_locale(request)
        updated = (
            NewsItem.objects.filter(id=pk, locale=locale, is_published=True)
            .update(views=F("views") + 1)
        )
        if updated == 0:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        views_value = (
            NewsItem.objects.filter(id=pk).values_list("views", flat=True).first()
        )
        return Response({"id": pk, "views": int(views_value or 0)})


class PeopleListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PersonPublicSerializer
    pagination_class = PublicPageNumberPagination

    def get_queryset(self):
        locale = _get_locale(self.request)
        qs = Person.objects.filter(locale=locale, is_published=True)

        role = self.request.query_params.get("role")
        if role:
            qs = qs.filter(role=role)

        degree_type = self.request.query_params.get("degreeType")
        if degree_type:
            qs = qs.filter(degree_type=degree_type)

        featured = self.request.query_params.get("featured")
        if featured is not None:
            if featured in ["true", "1", "True"]:
                qs = qs.filter(featured_home=True)
            elif featured in ["false", "0", "False"]:
                qs = qs.filter(featured_home=False)

        return qs.order_by("order", "id")


class PublicationsListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicationPublicSerializer
    pagination_class = PublicPageNumberPagination

    def get_queryset(self):
        locale = _get_locale(self.request)
        qs = Publication.objects.filter(locale=locale, is_published=True)

        year = self.request.query_params.get("year")
        if year and year.isdigit():
            qs = qs.filter(year=int(year))

        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(abstract__icontains=q))

        return qs.order_by("-year", "-id")


class ProjectsListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProjectPublicSerializer
    pagination_class = PublicPageNumberPagination

    def get_queryset(self):
        locale = _get_locale(self.request)
        qs = Project.objects.filter(locale=locale, is_published=True)

        status_value = self.request.query_params.get("status")
        if status_value:
            qs = qs.filter(status=status_value)

        featured = self.request.query_params.get("featured")
        if featured is not None:
            if str(featured).lower() in ("true", "1", "yes"):
                qs = qs.filter(featured=True)
            elif str(featured).lower() in ("false", "0", "no"):
                qs = qs.filter(featured=False)

        return qs.order_by("-start_date", "-id")


class PatentsListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PatentPublicSerializer
    pagination_class = PublicPageNumberPagination

    def get_queryset(self):
        locale = _get_locale(self.request)
        qs = Patent.objects.filter(locale=locale, is_published=True)

        status_value = self.request.query_params.get("status")
        if status_value:
            qs = qs.filter(status=status_value)

        return qs.order_by("-application_date", "-id")


class AboutView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        locale = _get_locale(request)
        page = (
            AboutPage.objects.prefetch_related("milestones", "facilities")
            .filter(locale=locale, is_published=True)
            .first()
        )
        if not page:
            return Response(
                {
                    "milestones": [],
                    "facilities": [],
                }
            )
        return Response(AboutPagePublicSerializer(page).data)


class HomeView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        locale = _get_locale(request)
        page = (
            HomePage.objects.prefetch_related("slides", "research_directions", "featured_projects")
            .filter(locale=locale, is_published=True)
            .first()
        )
        if not page:
            return Response({"slides": [], "directions": [], "featuredProjects": []})
        return Response(HomePagePublicSerializer(page).data)

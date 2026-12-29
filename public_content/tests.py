from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status

from .models import (
    NewsCategory,
    NewsItem,
    Person,
    Publication,
    Project,
    Patent,
    AboutPage,
    HomePage,
)


class PublicContentApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.locale = "zh-Hans"

        cls.news_category = NewsCategory.objects.create(name="实验室新闻", slug="lab", locale=cls.locale, is_published=True)
        cls.news = NewsItem.objects.create(
            title="测试新闻",
            summary="摘要",
            content="<p>正文</p>",
            category=cls.news_category,
            locale=cls.locale,
            is_published=True,
            published_at=timezone.now(),
        )

        cls.person = Person.objects.create(
            name="张教授",
            title="教授",
            role="mentor",
            degree_type="",
            order=1,
            locale=cls.locale,
            is_published=True,
        )

        cls.publication = Publication.objects.create(
            title="测试论文",
            authors="A, B",
            journal="CVPR",
            year=2024,
            abstract="摘要",
            locale=cls.locale,
            is_published=True,
        )

        cls.project = Project.objects.create(
            title="测试项目",
            status="ongoing",
            start_date=timezone.now().date(),
            description="描述",
            members=["A", "B"],
            featured=True,
            locale=cls.locale,
            is_published=True,
        )

        cls.patent = Patent.objects.create(
            title="测试专利",
            inventors=["A", "B"],
            patent_number="CN123",
            application_date=timezone.now().date(),
            status="审查中",
            locale=cls.locale,
            is_published=True,
        )

        cls.about = AboutPage.objects.create(locale=cls.locale, is_published=True)
        cls.home = HomePage.objects.create(locale=cls.locale, is_published=True)
        cls.home.featured_projects.add(cls.project)

    def test_public_about(self):
        res = self.client.get("/api/public/about/?locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("milestones", res.data)
        self.assertIn("facilities", res.data)

    def test_public_home(self):
        res = self.client.get("/api/public/home/?locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("slides", res.data)

    def test_public_news_list(self):
        res = self.client.get("/api/public/news-items/?page=1&page_size=10&locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)
        self.assertGreaterEqual(len(res.data["results"]), 1)

    def test_public_news_deep_link_uses_publication_locale_and_local_date(self):
        from datetime import datetime
        item = NewsItem.objects.create(title='Link', locale='en',
                                       published_at=datetime.fromisoformat('2026-04-30T18:00:00+00:00'))
        url = f'/api/public/news-items/{item.pk}/'
        self.assertEqual(self.client.get(url).data['date'], '2026-05-01')
        self.assertEqual(self.client.get(url).data['locale'], 'en')
        item.is_published = False
        item.save()
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_public_news_view_increment(self):
        res = self.client.post(f"/api/public/news-items/{self.news.id}/view/?locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data.get("id"), self.news.id)
        self.assertGreaterEqual(int(res.data.get("views") or 0), 1)

    def test_public_people_list(self):
        res = self.client.get("/api/public/people/?page=1&page_size=10&locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)
        self.assertGreaterEqual(len(res.data["results"]), 1)

    def test_public_publications_list(self):
        res = self.client.get("/api/public/publications/?page=1&page_size=10&locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)
        self.assertGreaterEqual(len(res.data["results"]), 1)

    def test_public_projects_list(self):
        res = self.client.get("/api/public/projects/?page=1&page_size=10&locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)
        self.assertGreaterEqual(len(res.data["results"]), 1)

    def test_public_patents_list(self):
        res = self.client.get("/api/public/patents/?page=1&page_size=10&locale=zh-Hans")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("results", res.data)
        self.assertGreaterEqual(len(res.data["results"]), 1)

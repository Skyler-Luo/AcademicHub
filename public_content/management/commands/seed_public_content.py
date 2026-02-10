from datetime import timedelta, date

from django.core.management.base import BaseCommand
from django.utils import timezone

from public_content.models import (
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


class Command(BaseCommand):
    help = "生成公开内容测试数据"

    def handle(self, *args, **options):
        locale = "zh-Hans"
        now = timezone.now()

        categories = [
            ("实验室动态", "lab-updates"),
            ("学术成果", "publications"),
            ("活动通知", "events"),
        ]
        category_map = {}
        for name, slug in categories:
            category, _ = NewsCategory.objects.get_or_create(
                locale=locale,
                name=name,
                defaults={"slug": slug},
            )
            category_map[name] = category

        news_items = [
            {
                "title": "实验室开放日圆满举办",
                "summary": "面向高校同学的实验室开放日顺利举行，现场展示多项研究成果。",
                "content": "本次开放日设置了项目展示、学术交流和研究方向介绍环节。",
                "views": 128,
                "published_at": now - timedelta(days=3),
                "category": category_map["实验室动态"],
            },
            {
                "title": "两篇论文被顶会录用",
                "summary": "实验室两篇论文被国际顶级会议录用，研究方向涵盖计算机视觉与多模态学习。",
                "content": "研究团队在多模态表示学习方面取得新进展。",
                "views": 356,
                "published_at": now - timedelta(days=12),
                "category": category_map["学术成果"],
            },
            {
                "title": "春季学术沙龙通知",
                "summary": "本周五举行学术沙龙，欢迎报名参与。",
                "content": "主题包括医疗影像分析、三维视觉重建等。",
                "views": 89,
                "published_at": now - timedelta(days=1),
                "category": category_map["活动通知"],
            },
            {
                "title": "实验室成员获奖",
                "summary": "实验室研究生在国际竞赛中获得二等奖。",
                "content": "项目聚焦于真实场景下的视觉理解。",
                "views": 211,
                "published_at": now - timedelta(days=20),
                "category": category_map["实验室动态"],
            },
            {
                "title": "研究报告发布：多模态感知",
                "summary": "发布最新研究报告，梳理多模态感知领域的关键进展。",
                "content": "报告覆盖数据集、基准和开源资源。",
                "views": 174,
                "published_at": now - timedelta(days=8),
                "category": category_map["学术成果"],
            },
            {
                "title": "暑期实习招募开启",
                "summary": "面向本科生与研究生开放暑期实习名额。",
                "content": "请发送简历与研究兴趣至实验室邮箱。",
                "views": 512,
                "published_at": now - timedelta(days=5),
                "category": category_map["活动通知"],
            },
        ]
        for item in news_items:
            NewsItem.objects.get_or_create(
                locale=locale,
                title=item["title"],
                defaults=item,
            )

        people = [
            {
                "name": "王海宁",
                "title": "教授",
                "role": "mentor",
                "degree_type": "",
                "research": "三维视觉、机器人感知",
                "email": "hnwang@example.com",
                "company": "计算机学院",
                "order": 1,
            },
            {
                "name": "李晓雨",
                "title": "副教授",
                "role": "mentor",
                "degree_type": "",
                "research": "多模态学习、视觉语言",
                "email": "xyli@example.com",
                "company": "人工智能研究院",
                "order": 2,
            },
            {
                "name": "陈思源",
                "title": "实验室成员",
                "role": "student",
                "degree_type": "phd",
                "research": "医学影像分析",
                "email": "sychan@example.com",
                "company": "研究生院",
                "order": 10,
            },
            {
                "name": "周博文",
                "title": "实验室成员",
                "role": "student",
                "degree_type": "master",
                "research": "多视图几何",
                "email": "bwzhou@example.com",
                "company": "研究生院",
                "order": 11,
            },
            {
                "name": "孙可欣",
                "title": "实验室成员",
                "role": "alumni",
                "degree_type": "master",
                "research": "视觉表征学习",
                "email": "kxsun@example.com",
                "company": "深度科技",
                "order": 20,
            },
        ]
        for person in people:
            Person.objects.get_or_create(
                locale=locale,
                name=person["name"],
                role=person["role"],
                defaults=person,
            )

        publications = [
            {
                "title": "Learning Unified 3D Representations with Multi-Modal Supervision",
                "authors": "H. Wang, X. Li, S. Chen",
                "journal": "CVPR",
                "year": 2024,
                "abstract": "提出一种统一的三维表示学习框架。",
                "doi_link": "https://doi.org/10.0000/example1",
                "code_link": "https://github.com/example/unified-3d",
            },
            {
                "title": "Efficient Medical Image Segmentation via Adaptive Fusion",
                "authors": "S. Chen, B. Zhou",
                "journal": "MICCAI",
                "year": 2023,
                "abstract": "提出自适应融合机制提升分割性能。",
                "doi_link": "https://doi.org/10.0000/example2",
                "code_link": "https://github.com/example/med-seg",
            },
            {
                "title": "Cross-Modal Retrieval with Contextual Alignment",
                "authors": "X. Li, K. Sun",
                "journal": "ACM MM",
                "year": 2022,
                "abstract": "研究跨模态检索中的上下文对齐方法。",
                "doi_link": "https://doi.org/10.0000/example3",
                "code_link": "https://github.com/example/cmr",
            },
        ]
        for pub in publications:
            Publication.objects.get_or_create(
                locale=locale,
                title=pub["title"],
                year=pub["year"],
                defaults=pub,
            )

        projects = [
            {
                "title": "城市三维建模平台",
                "status": "ongoing",
                "start_date": date(2024, 1, 10),
                "description": "面向城市级场景的高精度三维建模与渲染。",
                "members": "王海宁, 陈思源, 周博文",
                "website_link": "https://example.com/city3d",
            },
            {
                "title": "多模态智能诊断系统",
                "status": "ongoing",
                "start_date": date(2023, 9, 1),
                "description": "融合影像与文本信息的智能诊断辅助系统。",
                "members": "李晓雨, 陈思源",
                "website_link": "https://example.com/med",
                "code_link": "https://github.com/example/med",
                "featured": True,
            },
            {
                "title": "视觉语言协同检索",
                "status": "completed",
                "start_date": date(2022, 5, 1),
                "end_date": date(2024, 2, 20),
                "description": "构建视觉与语言协同的检索框架。",
                "members": "李晓雨, 孙可欣",
                "website_link": "https://example.com/vl",
                "code_link": "https://github.com/example/vl",
            },
        ]
        created_projects = []
        for project in projects:
            project_obj, _ = Project.objects.get_or_create(
                locale=locale,
                title=project["title"],
                defaults=project,
            )
            created_projects.append(project_obj)

        patents = [
            {
                "title": "基于多模态融合的视觉识别方法",
                "inventors": "王海宁, 李晓雨",
                "patent_number": "CN202410001",
                "application_date": date(2024, 3, 10),
                "status": "审查中",
            },
            {
                "title": "三维重建中的关键点筛选装置",
                "inventors": "陈思源, 周博文",
                "patent_number": "CN202310233",
                "application_date": date(2023, 11, 5),
                "status": "已公开",
            },
        ]
        for patent in patents:
            Patent.objects.get_or_create(
                locale=locale,
                title=patent["title"],
                patent_number=patent["patent_number"],
                defaults=patent,
            )

        about_page, _ = AboutPage.objects.get_or_create(locale=locale)
        if not about_page.milestones.exists():
            milestones = [
                {"year": "2018", "month": "09", "title": "实验室成立", "description": "聚焦视觉智能与多模态学习。", "order": 1},
                {"year": "2021", "month": "06", "title": "开放共享平台", "description": "发布首个开源数据集。", "order": 2},
                {"year": "2024", "month": "03", "title": "成果转化", "description": "多项技术进入产业合作。", "order": 3},
            ]
            for milestone in milestones:
                AboutMilestone.objects.create(page=about_page, locale=locale, **milestone)

        if not about_page.facilities.exists():
            facilities = [
                {"title": "智能感知实验区", "description": "高性能GPU集群与多模态采集设备。", "order": 1},
                {"title": "机器人协作平台", "description": "多机器人协同与真实场景测试。", "order": 2},
            ]
            for facility in facilities:
                AboutFacility.objects.create(page=about_page, locale=locale, **facility)

        home_page, _ = HomePage.objects.get_or_create(locale=locale)
        if not home_page.slides.exists():
            slides = [
                {"title": "视觉智能研究", "description": "从感知到认知的全面探索。", "link": "/research", "order": 1},
                {"title": "多模态创新", "description": "融合视觉、语言与知识。", "link": "/news", "order": 2},
            ]
            for slide in slides:
                HomeSlide.objects.create(page=home_page, locale=locale, **slide)

        if not home_page.research_directions.exists():
            directions = [
                {"title": "三维视觉", "description": "面向真实世界的三维理解。", "icon": "cube", "projects_count": 6, "order": 1},
                {"title": "医学影像", "description": "智能诊疗与辅助决策。", "icon": "heart", "projects_count": 4, "order": 2},
                {"title": "视觉语言", "description": "跨模态对齐与生成。", "icon": "message", "projects_count": 3, "order": 3},
            ]
            for direction in directions:
                ResearchDirection.objects.create(page=home_page, locale=locale, **direction)

        if not home_page.featured_projects.exists():
            featured = [project for project in created_projects if project.featured][:2]
            if not featured:
                featured = created_projects[:2]
            home_page.featured_projects.set(featured)

        self.stdout.write(self.style.SUCCESS("公开内容测试数据已生成"))

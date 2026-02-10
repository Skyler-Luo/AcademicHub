from django.db import models
from django.utils import timezone


class PublicBaseModel(models.Model):
    locale = models.CharField(max_length=20, default="zh-Hans", db_index=True, verbose_name="语言")
    is_published = models.BooleanField(default=True, db_index=True, verbose_name="是否发布")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        abstract = True


class NewsCategory(PublicBaseModel):
    name = models.CharField(max_length=100, verbose_name="分类名称")
    slug = models.SlugField(max_length=120, blank=True, verbose_name="标识")

    class Meta:
        verbose_name = "新闻分类"
        verbose_name_plural = "新闻分类"
        ordering = ["name", "id"]
        indexes = [
            models.Index(fields=["locale", "name"]),
            models.Index(fields=["locale", "slug"]),
        ]

    def __str__(self):
        return self.name


class NewsItem(PublicBaseModel):
    title = models.CharField(max_length=200, verbose_name="标题")
    summary = models.TextField(blank=True, default="", verbose_name="摘要")
    content = models.TextField(blank=True, default="", verbose_name="正文内容")
    cover = models.ImageField(upload_to="public/news/%Y/%m/%d/", blank=True, null=True, verbose_name="封面图")
    category = models.ForeignKey(
        NewsCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="news_items",
        verbose_name="分类",
    )
    views = models.IntegerField(default=0, verbose_name="浏览量")
    published_at = models.DateTimeField(default=timezone.now, db_index=True, verbose_name="发布时间")

    class Meta:
        verbose_name = "新闻"
        verbose_name_plural = "新闻"
        ordering = ["-published_at", "-id"]
        indexes = [
            models.Index(fields=["locale", "is_published", "published_at"]),
        ]

    def __str__(self):
        return self.title


class Person(PublicBaseModel):
    ROLE_CHOICES = [
        ("mentor", "导师"),
        ("student", "学生"),
        ("alumni", "校友"),
    ]
    DEGREE_CHOICES = [
        ("undergraduate", "本科"),
        ("master", "硕士"),
        ("phd", "博士"),
    ]
    name = models.CharField(max_length=100, verbose_name="姓名")
    title = models.CharField(max_length=200, blank=True, default="", verbose_name="头衔/职称")
    avatar = models.ImageField(upload_to="public/people/%Y/%m/%d/", blank=True, null=True, verbose_name="头像")
    research = models.TextField(blank=True, default="", verbose_name="研究方向")
    bio = models.TextField(blank=True, default="", verbose_name="个人简介")
    publications_count = models.IntegerField(default=0, verbose_name="论文数量")
    email = models.EmailField(blank=True, default="", verbose_name="邮箱")
    company = models.CharField(max_length=200, blank=True, default="", verbose_name="单位/公司")
    homepage = models.URLField(blank=True, default="", verbose_name="个人主页")
    role = models.CharField(max_length=30, blank=True, default="", choices=ROLE_CHOICES, db_index=True, verbose_name="角色")
    degree_type = models.CharField(
        max_length=30, blank=True, default="", choices=DEGREE_CHOICES, db_index=True, verbose_name="学位类型"
    )
    order = models.IntegerField(default=0, db_index=True, verbose_name="排序权重")
    featured_home = models.BooleanField(default=False, db_index=True, verbose_name="首页展示")

    class Meta:
        verbose_name = "团队成员"
        verbose_name_plural = "团队成员"
        ordering = ["order", "id"]
        indexes = [
            models.Index(fields=["locale", "is_published", "order"]),
            models.Index(fields=["locale", "role", "degree_type"], name="public_cont_loc_role_deg_idx"),
            models.Index(fields=["locale", "is_published", "featured_home"]),
        ]

    def __str__(self):
        return self.name


class Publication(PublicBaseModel):
    title = models.CharField(max_length=300, verbose_name="标题")
    authors = models.TextField(blank=True, default="", verbose_name="作者")
    journal = models.CharField(max_length=200, blank=True, default="", verbose_name="期刊/会议")
    year = models.IntegerField(blank=True, null=True, db_index=True, verbose_name="年份")
    abstract = models.TextField(blank=True, default="", verbose_name="摘要")
    pdf = models.FileField(upload_to="public/publications/%Y/%m/%d/", blank=True, null=True, verbose_name="PDF文件")
    pdf_link = models.URLField(blank=True, default="", verbose_name="PDF链接")
    doi_link = models.URLField(blank=True, default="", verbose_name="DOI链接")
    code_link = models.URLField(blank=True, default="", verbose_name="代码链接")

    class Meta:
        verbose_name = "学术论文"
        verbose_name_plural = "学术论文"
        ordering = ["-year", "-id"]
        indexes = [
            models.Index(fields=["locale", "is_published", "year"]),
        ]

    def __str__(self):
        return self.title


class Project(PublicBaseModel):
    STATUS_CHOICES = [
        ("ongoing", "进行中"),
        ("completed", "已完成"),
        ("paused", "已暂停"),
        ("planning", "规划中"),
    ]

    title = models.CharField(max_length=200, verbose_name="项目名称")
    status = models.CharField(max_length=30, blank=True, default="", choices=STATUS_CHOICES, db_index=True, verbose_name="状态")
    start_date = models.DateField(blank=True, null=True, db_index=True, verbose_name="开始日期")
    end_date = models.DateField(blank=True, null=True, verbose_name="结束日期")
    description = models.TextField(blank=True, default="", verbose_name="项目描述")
    members = models.TextField(blank=True, default="", verbose_name="成员")
    website_link = models.URLField(blank=True, default="", verbose_name="项目网站")
    code_link = models.URLField(blank=True, default="", verbose_name="代码仓库")
    cover = models.ImageField(upload_to="public/projects/%Y/%m/%d/", blank=True, null=True, verbose_name="封面图")
    featured = models.BooleanField(default=False, db_index=True, verbose_name="是否精选")

    class Meta:
        verbose_name = "研究项目"
        verbose_name_plural = "研究项目"
        ordering = ["-start_date", "-id"]
        indexes = [
            models.Index(fields=["locale", "is_published", "featured"]),
            models.Index(fields=["locale", "is_published", "start_date"]),
        ]

    def __str__(self):
        return self.title


class Patent(PublicBaseModel):
    STATUS_CHOICES = [
        ("申请中", "申请中"),
        ("已公开", "已公开"),
        ("审查中", "审查中"),
        ("已授权", "已授权"),
        ("已驳回", "已驳回"),
        ("已失效", "已失效"),
    ]

    title = models.CharField(max_length=300, verbose_name="专利名称")
    inventors = models.TextField(blank=True, default="", verbose_name="发明人")
    patent_number = models.CharField(max_length=120, blank=True, default="", verbose_name="专利号")
    application_date = models.DateField(blank=True, null=True, db_index=True, verbose_name="申请日期")
    grant_date = models.DateField(blank=True, null=True, verbose_name="授权日期")
    status = models.CharField(
        max_length=50,
        blank=True,
        default="",
        choices=STATUS_CHOICES,
        db_index=True,
        verbose_name="状态",
    )

    class Meta:
        verbose_name = "专利"
        verbose_name_plural = "专利"
        ordering = ["-application_date", "-id"]
        indexes = [
            models.Index(fields=["locale", "is_published", "application_date"]),
        ]

    def __str__(self):
        return self.title


class AboutPage(PublicBaseModel):
    intro_title = models.CharField(max_length=200, blank=True, default="", verbose_name="简介标题")
    intro_paragraphs = models.TextField(blank=True, default="", verbose_name="简介文本")
    intro_image = models.ImageField(
        upload_to="public/about/%Y/%m/%d/",
        blank=True,
        null=True,
        verbose_name="简介图片",
    )

    class Meta:
        verbose_name = "About 页面配置"
        verbose_name_plural = "About 页面配置"
        ordering = ["locale", "id"]
        constraints = [
            models.UniqueConstraint(fields=["locale"], name="unique_about_page_locale"),
        ]

    def __str__(self):
        return f"About({self.locale})"


class AboutMilestone(PublicBaseModel):
    page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name="milestones", verbose_name="页面")
    year = models.CharField(max_length=20, blank=True, default="", verbose_name="年份")
    month = models.CharField(max_length=20, blank=True, default="", verbose_name="月份")
    title = models.CharField(max_length=200, blank=True, default="", verbose_name="标题")
    description = models.TextField(blank=True, default="", verbose_name="描述")
    image = models.ImageField(upload_to="public/about/milestones/%Y/%m/%d/", blank=True, null=True, verbose_name="图片")
    order = models.IntegerField(default=0, db_index=True, verbose_name="排序")

    class Meta:
        verbose_name = "About 里程碑"
        verbose_name_plural = "About 里程碑"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title or self.year


class AboutFacility(PublicBaseModel):
    page = models.ForeignKey(AboutPage, on_delete=models.CASCADE, related_name="facilities", verbose_name="页面")
    title = models.CharField(max_length=200, blank=True, default="", verbose_name="标题")
    description = models.TextField(blank=True, default="", verbose_name="描述")
    image = models.ImageField(upload_to="public/about/facilities/%Y/%m/%d/", blank=True, null=True, verbose_name="图片")
    order = models.IntegerField(default=0, db_index=True, verbose_name="排序")

    class Meta:
        verbose_name = "About 设施"
        verbose_name_plural = "About 设施"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class HomePage(PublicBaseModel):
    featured_projects = models.ManyToManyField(Project, blank=True, related_name="featured_on_pages", verbose_name="精选项目")

    class Meta:
        verbose_name = "Home 页面配置"
        verbose_name_plural = "Home 页面配置"
        ordering = ["locale", "id"]
        constraints = [
            models.UniqueConstraint(fields=["locale"], name="unique_home_page_locale"),
        ]

    def __str__(self):
        return f"Home({self.locale})"


class HomeSlide(PublicBaseModel):
    page = models.ForeignKey(HomePage, on_delete=models.CASCADE, related_name="slides", verbose_name="页面")
    title = models.CharField(max_length=200, blank=True, default="", verbose_name="标题")
    description = models.TextField(blank=True, default="", verbose_name="描述")
    image = models.ImageField(upload_to="public/home/slides/%Y/%m/%d/", blank=True, null=True, verbose_name="图片")
    link = models.CharField(max_length=300, blank=True, default="", verbose_name="链接")
    order = models.IntegerField(default=0, db_index=True, verbose_name="排序")

    class Meta:
        verbose_name = "Home 轮播图"
        verbose_name_plural = "Home 轮播图"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class ResearchDirection(PublicBaseModel):
    page = models.ForeignKey(HomePage, on_delete=models.CASCADE, related_name="research_directions", verbose_name="页面")
    title = models.CharField(max_length=200, blank=True, default="", verbose_name="方向名称")
    description = models.TextField(blank=True, default="", verbose_name="方向描述")
    image = models.ImageField(upload_to="public/home/directions/%Y/%m/%d/", blank=True, null=True, verbose_name="图片")
    icon = models.CharField(max_length=50, blank=True, default="", verbose_name="图标")
    projects_count = models.IntegerField(default=0, verbose_name="项目数量")
    order = models.IntegerField(default=0, db_index=True, verbose_name="排序")

    class Meta:
        verbose_name = "Home 研究方向"
        verbose_name_plural = "Home 研究方向"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

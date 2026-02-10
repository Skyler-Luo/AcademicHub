<div align="center">
  <img src="cvlab/src/assets/logo.png" alt="AcademicHub Logo" width="160" height="160" />
  
  <h1>AcademicHub</h1>
  
  <p>
    <strong>一个现代化、全栈式的学术实验室管理与展示平台</strong>
  </p>

  <p>
    <a href="#features">功能特性</a> •
    <a href="#tech-stack">技术栈</a> •
    <a href="#getting-started">快速开始</a> •
    <a href="#project-structure">项目结构</a> •
    <a href="#deployment">部署建议</a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Django-5.1-092E20?style=flat-square&logo=django&logoColor=white" alt="Django" />
    <img src="https://img.shields.io/badge/Vue.js-3.x-4FC08D?style=flat-square&logo=vue.js&logoColor=white" alt="Vue" />
    <img src="https://img.shields.io/badge/Element_Plus-2.x-409EFF?style=flat-square&logo=element-plus&logoColor=white" alt="Element Plus" />
    <img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg?style=flat-square" alt="License" />
  </p>
</div>

---

## 📖 项目简介

**AcademicHub** 专为高校计算机视觉实验室（CV Lab）及科研团队量身打造。它不仅仅是一个展示实验室成果的门户网站，更是一个集成了内部协作、资源管理、学术交流的综合性数字化平台。

项目采用前后端分离架构，前端基于 **Vue 3** 生态构建，提供流畅的交互体验；后端基于 **Django 5** 与 **DRF**，确保系统的稳健与可扩展性。

## ✨ 功能特性

### 🌏 公共门户
旨在提升实验室的学术影响力与对外形象。

| 模块           | 描述                                                              |
| :------------- | :---------------------------------------------------------------- |
| **🏠 首页展示** | 包含动态视觉效果（3D 悬浮、脉动光晕）、实验室简介、最新动态轮播。 |
| **🔬 研究方向** | 详细展示实验室的核心研究领域，支持图文并茂的介绍。                |
| **🏆 成果展示** | 结构化展示科研项目、发表论文（支持链接跳转）、专利及获奖情况。    |
| **👥 团队风采** | 教授、在读学生、校友的个人主页，展示详细履历与研究兴趣。          |
| **📰 新闻动态** | 实验室最新学术活动、讲座预告、新闻发布系统。                      |
| **🌐 多语言**   | 原生支持 **中文/English** 一键切换 (i18n)，适应国际化需求。       |

### 🔐 内部协作系统
为团队成员提供高效的日常管理与交流工具。

*   **身份认证与权限**
    *   基于 JWT 的安全认证体系。
    *   精细的角色管理：管理员 (Admin)、教师 (Professor)、学生 (Student)。
*   **📚 知识沉淀**
    *   集成 **ByteMD** Markdown 编辑器，支持数学公式 ($LaTeX$)、代码高亮、Mermaid 流程图。
    *   支持文章分类、标签系统、字数统计。
    *   互动功能：点赞、收藏、富文本评论（支持 Emoji 与图片）。
*   **📅 日程管理**
    *   基于 **FullCalendar** 的可视化日历。
    *   支持创建组会、报告、Deadline 等多种事件类型。
    *   **邮件提醒**：事件开始前自动发送邮件通知。
*   **📂 资源中心**
    *   实验室内部文档、数据集、常用软件的上传与下载。
    *   支持文件类型识别与权限控制。
*   **🔔 实时通知**
    *   基于 **WebSocket (Django Channels)** 的全双工通信。
    *   实时推送文章评论、点赞、日程提醒等消息。
*   **🔍 全局搜索**
    *   支持对文章标题、内容、用户、资源进行全站检索。
*   **📊 数据看板**
    *   个人维度的活跃度分析。
    *   实验室维度的成果统计图表 (ECharts)。

## 🛠 技术栈

<table width="100%">
  <tr>
    <th width="50%">Backend (后端)</th>
    <th width="50%">Frontend (前端)</th>
  </tr>
  <tr>
    <td valign="top">
      <ul>
        <li><strong>Core</strong>: Python 3.10+, Django 5.1</li>
        <li><strong>API</strong>: Django REST Framework (DRF)</li>
        <li><strong>Real-time</strong>: Django Channels, Daphne, Redis</li>
        <li><strong>Auth</strong>: SimpleJWT (JSON Web Token)</li>
        <li><strong>Database</strong>: SQLite (Dev) / PostgreSQL (Prod)</li>
        <li><strong>Tools</strong>: Pandas, NumPy, Pillow, Markdown</li>
      </ul>
    </td>
    <td valign="top">
      <ul>
        <li><strong>Core</strong>: Vue.js 3 (Composition API)</li>
        <li><strong>State</strong>: Pinia</li>
        <li><strong>Router</strong>: Vue Router 4</li>
        <li><strong>UI Framework</strong>: Element Plus</li>
        <li><strong>Styling</strong>: Tailwind CSS, SCSS</li>
        <li><strong>Visualization</strong>: Apache ECharts</li>
        <li><strong>Editor</strong>: ByteMD</li>
        <li><strong>Build</strong>: Vue CLI / Webpack</li>
      </ul>
    </td>
  </tr>
</table>

## 🚀 快速开始

### 环境要求
*   **Python**: 3.10 或更高版本
*   **Node.js**: 16.x 或更高版本

### 1. 后端设置

```bash
# 1. 克隆项目 (如果是从仓库下载)
git clone https://github.com/yourusername/AcademicHub.git
cd AcademicHub

# 2. 创建并激活虚拟环境
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 5. 创建超级管理员
python manage.py createsuperuser

# 6. 启动开发服务器
python manage.py runserver
```

### 2. 前端设置

```bash
# 1. 进入前端目录
cd cvlab

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run serve
```

访问地址:
*   前端页面: `http://localhost:8080`
*   后端 API: `http://localhost:8000`
*   后台管理: `http://localhost:8000/admin`

<h2 id="project-structure">📂 项目结构</h2>

```text
AcademicHub/
├── 📂 AcademicHub/        # Django 核心配置 (Settings, URLconf, ASGI/WSGI)
├── 📂 accounts/           # 用户认证、个人资料、角色管理
├── 📂 articles/           # 博客文章、Markdown 编辑、分类标签
├── 📂 calendar_events/    # 日历、日程事件、邮件提醒
├── 📂 comments/           # 评论系统 (支持多级回复、富文本)
├── 📂 cvlab/              # Vue 3 前端源代码
│   ├── public/            # 静态资源 (favicon, index.html)
│   └── src/
│       ├── assets/        # 图片、样式、字体
│       ├── components/    # 组件库
│       │   ├── common/    # 通用组件 (语言切换等)
│       │   ├── home/      # 首页相关组件
│       │   ├── internal/  # 内部系统组件 (编辑器, 卡片等)
│       │   ├── layout/    # 布局组件 (Header, Footer)
│       │   └── team/      # 团队展示组件
│       ├── locales/       # i18n 多语言文件 (en.js, zh.js)
│       ├── plugins/       # Vue 插件 (i18n等)
│       ├── router/        # 路由配置
│       ├── services/      # API 请求封装 (Axios)
│       ├── store/         # Pinia 状态管理
│       └── views/         # 页面视图
│           ├── internal/  # 内部系统页面 (Dashboard, Articles)
│           └── public/    # 公共门户页面 (Home, News, Team)
├── 📂 documents/          # 文件上传与管理
├── 📂 notifications/      # 消息通知 (WebSocket Consumers)
├── 📂 public_content/     # 门户内容管理 (新闻, 成员, 研究方向)
├── 📂 search/             # 全局搜索逻辑
├── 📄 manage.py           # Django 命令行工具
└── 📄 requirements.txt    # 后端依赖列表
```

<h2 id="management-commands">💻 常用管理命令 (Management Commands)</h2>

项目包含了一些自定义的 Django 管理命令，用于维护和初始化系统：

*   **填充测试数据**:
    ```bash
    python manage.py seed_public_content
    ```
    生成初始的新闻、研究方向、团队成员等公共门户内容。

*   **更新文章字数**:
    ```bash
    python manage.py update_word_count
    ```
    重新计算并更新所有文章的字数统计。

*   **发送日程提醒**:
    ```bash
    python manage.py send_event_reminders
    ```
    检查即将到期的日程，并通过邮件发送提醒（建议配合 Crontab 使用）。

## 🚀 部署建议

### 生产环境配置
在生产环境中，请修改 `AcademicHub/settings.py`：

1.  **关闭调试模式**: `DEBUG = False`
2.  **设置允许域名**: `ALLOWED_HOSTS = ['yourdomain.com']`
3.  **配置数据库**: 推荐使用 PostgreSQL。
4.  **静态文件**: 配置 `STATIC_ROOT` 并运行 `python manage.py collectstatic`。

### 服务运行
*   **Django**: 建议使用 `Gunicorn` 或 `Daphne` (如果使用 WebSocket) 运行。
    ```bash
    daphne -b 0.0.0.0 -p 8000 AcademicHub.asgi:application
    ```
*   **Vue**: 构建静态文件并使用 Nginx 托管。
    ```bash
    cd cvlab
    npm run build
    ```
    将 `dist` 目录部署到 Nginx，并配置反向代理指向 Django 后端。

## ⚙️ 常见配置

### 跨域配置
在开发环境中，前端通常运行在 `8080` 或 `5173` 端口。请在 `AcademicHub/settings.py` 中确认：

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]
```

### 数据库切换
默认使用 **SQLite**，适合开发和轻量级部署。如需切换到 **PostgreSQL** 或 **MySQL**，请在 `AcademicHub/settings.py` 中修改 `DATABASES` 配置，并安装相应的 Python 驱动 (如 `psycopg2` 或 `mysqlclient`)。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1.  Fork 本仓库
2.  新建分支 (`git checkout -b feature/AmazingFeature`)
3.  提交更改 (`git commit -m 'Add some AmazingFeature'`)
4.  推送到分支 (`git push origin feature/AmazingFeature`)
5.  提交 Pull Request

## 📄 许可证

本项目基于 Apache License 2.0 许可证开源。详情请参阅 [LICENSE](LICENSE) 文件。

---

<div align="center">
  <p>Made with ❤️ by AcademicHub Team</p>
</div>

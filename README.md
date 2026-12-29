<div align="center">
  <img src="cvlab/src/assets/logo.png" alt="AcademicHub Logo" width="160" height="160" />
  
  <h1>AcademicHub</h1>
  
  <p>
    <strong>一个现代化、全栈式的学术实验室管理与展示平台</strong>
  </p>

  <p>
    <a href="#project-intro">项目简介</a> •
    <a href="#features">功能特性</a> •
    <a href="#tech-stack">技术栈</a> •
    <a href="#getting-started">快速开始</a> •
    <a href="#project-structure">项目结构</a> •
    <a href="#deployment">部署建议</a> •
    <a href="#common-config">常见配置</a> •
    <a href="#contributing">贡献</a> •
    <a href="#license">许可证</a>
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

<h2 id="project-intro">📖 项目简介</h2>

**AcademicHub** 专为高校计算机视觉实验室（CV Lab）及科研团队量身打造。它不仅仅是一个展示实验室成果的门户网站，更是一个集成了内部协作、资源管理、学术交流的综合性数字化平台。

项目采用前后端分离架构，前端基于 **Vue 3** 生态构建，提供流畅的交互体验；后端基于 **Django 5** 与 **DRF**，确保系统的稳健与可扩展性。

<h2 id="features">✨ 功能特性</h2>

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
    *   账号角色包括访客、普通用户和管理员。Django 的职员和超级用户标记独立于账号角色。
*   **📚 知识沉淀**
    *   集成 **ByteMD** Markdown 编辑器，支持数学公式 ($LaTeX$)、代码高亮、Mermaid 流程图。
    *   支持文章分类、标签系统、字数统计。
    *   互动功能：点赞、收藏、富文本评论（支持 Emoji 与图片）。
*   **📅 日程管理**
    *   月历支持按天查看日程，跨日事件会显示在覆盖的每一天。
    *   支持创建组会、报告、Deadline 等多种事件类型。
    *   启用邮件服务并定期执行提醒命令后，临近日程会同时发送站内通知和邮件。
*   **📂 资源中心**
    *   支持 PDF、Office 文档、常见图片、纯文本和 Markdown，单个文件最大 50 MB。
    *   支持文件类型识别与权限控制。
*   **🔔 实时通知**
    *   基于 **WebSocket (Django Channels)** 的全双工通信。
    *   实时推送文章评论、点赞、日程提醒等消息。
*   **🔍 全局搜索**
    *   支持检索已发布文章的标题、正文、摘要，以及资源的文件名和描述。
*   **📊 数据看板**
    *   个人维度的活跃度分析。
    *   实验室维度的成果统计图表 (ECharts)。

<h2 id="tech-stack">🛠 技术栈</h2>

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
        <li><strong>Real-time</strong>: Django Channels, Daphne (默认使用内存通道层)</li>
        <li><strong>Auth</strong>: SimpleJWT (JSON Web Token)</li>
        <li><strong>Database</strong>: SQLite (默认)</li>
        <li><strong>Tools</strong>: Pandas, NumPy, Pillow, Markdown</li>
      </ul>
    </td>
    <td valign="top">
      <ul>
        <li><strong>Core</strong>: Vue.js 3 (Composition API)</li>
        <li><strong>State</strong>: Pinia</li>
        <li><strong>Router</strong>: Vue Router 4</li>
        <li><strong>UI Framework</strong>: Element Plus</li>
        <li><strong>Styling</strong>: SCSS</li>
        <li><strong>Visualization</strong>: Apache ECharts</li>
        <li><strong>Editor</strong>: ByteMD</li>
        <li><strong>Build</strong>: Vue CLI / Webpack</li>
      </ul>
    </td>
  </tr>
</table>

<h2 id="getting-started">🚀 快速开始</h2>

### 环境要求
*   **Python**: 3.10 或更高版本
*   **Node.js**: 推荐使用 22.17 或更高的 22.x 版本

### 1. 后端设置

```bash
# 1. 克隆项目
git clone https://github.com/Skyler-Luo/AcademicHub.git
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
npm ci

# 3. 启动开发服务器
npm run serve
```

访问地址:
*   前端页面: `http://localhost:8080`
*   后端 API: `http://localhost:8000`
*   后台管理: `http://localhost:8000/admin`

### 3. 运行测试

在项目根目录激活虚拟环境后执行以下命令。Django 测试使用独立数据库和临时上传目录。

```bash
python -m pip install -r requirements-test.txt
python manage.py test
cd cvlab
npm ci
npm test
npm run build
```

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

<h2 id="deployment">🚀 部署建议</h2>

### 生产环境配置
通过进程环境变量配置 Django。开发环境默认仅接受本机域名，首次启动时会在项目根目录生成不纳入版本控制的 `.django-dev-key`。从旧版升级后需要重新登录。

* 设置 `DJANGO_DEBUG=false`，并通过 `DJANGO_SECRET_KEY` 提供独立、持久的随机密钥。所有服务实例应使用相同的密钥。
* 设置 `DJANGO_ALLOWED_HOSTS`，多个域名用英文逗号分隔。若前端跨域访问，请将完整来源写入 `DJANGO_CORS_ALLOWED_ORIGINS`。同源部署可留空。
* 生产模式下，会话和 CSRF Cookie 仅通过 HTTPS 发送。请在入口代理配置 HTTPS 跳转和 HSTS。若 Django 直接处理 HTTPS，可在验证证书和代理行为后设置 `DJANGO_SECURE_SSL_REDIRECT=true`、`DJANGO_SECURE_HSTS_SECONDS`（秒）。默认不强制跳转，HSTS 默认为 0。
* 更新已有站点前先备份数据库和上传目录。运行 `python manage.py migrate` 应用迁移。本次将文章摘要长度扩展到 200，资源 MIME 类型字段扩展到 127。
* 运行 `python manage.py collectstatic` 收集静态文件。部署多个进程时请为 Channels 配置共享的通道层。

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

<h2 id="common-config">⚙️ 常见配置</h2>

### 文章、日程和提醒

* 作者和超级用户可管理文章。在编辑页点击“发布文章”会公开草稿。已发布的文章可选择“转为草稿”，确认后保存当前修改并停止公开展示。
* 日程管理员可在“事件类型”中停用或恢复类型。停用后，旧日程仍保留该类型，新建日程不能选用。
* 在评论里用空格或标点隔开 `@用户名`。用户名可包含点号、连字符和加号。`@all` 会提醒可查看文章的启用账号，同一条评论不会重复通知，也不会通知评论者本人。

### 邮件和密码找回

注册时可选填邮箱，已有账号可以在个人资料里补充。登录页的“忘记密码”需要用户名和绑定邮箱。链接一小时内有效，成功重置后不能重复使用。修改密码后需重新登录，旧访问令牌、刷新令牌和通知连接都会失效。

| 环境变量 | 用途 |
| --- | --- |
| `DJANGO_FRONTEND_URL` | 邮件中链接的站点地址。开发环境默认为 `http://localhost:8080`，生产环境填写对外的 HTTPS 地址 |
| `DJANGO_EMAIL_HOST`、`DJANGO_EMAIL_PORT` | SMTP 主机和端口，默认端口为 587。未配置主机时不发送邮件 |
| `DJANGO_EMAIL_HOST_USER`、`DJANGO_EMAIL_HOST_PASSWORD` | SMTP 账号和授权凭证，由运行环境提供 |
| `DJANGO_DEFAULT_FROM_EMAIL` | 发件地址，默认使用 SMTP 账号 |
| `DJANGO_EMAIL_USE_TLS`、`DJANGO_EMAIL_USE_SSL` | 默认使用 STARTTLS。直接使用 SSL 时设置 `DJANGO_EMAIL_USE_SSL=true` 和相应端口 |

未配置邮件服务或前端地址时，找回密码页面会提示联系管理员。部署前端时，请将 `/reset-password`、`/news` 等前端路由回退到 `index.html`，并保留 `/api/`、`/media/` 和 `/ws/` 的服务端路由。

### 日程提醒

`python manage.py send_event_reminders` 会检查未来 30 分钟内的日程。部署时可用已有的任务调度器每 5 分钟执行一次。启用账号会收到站内提醒，有邮箱的账号还会收到独立邮件。站点进程本身不定时执行该命令。重复运行不会重复提醒同一场次，修改开始时间后会重新安排提醒。邮件发送失败会写入日志，已发出的站内提醒仍然保留。

### 跨域配置
开发环境已允许 localhost 和 127.0.0.1 的 8080、5173 端口。如需调整，请通过 `DJANGO_CORS_ALLOWED_ORIGINS` 设置完整列表，例如 `http://localhost:8080,http://localhost:5173`。

### 数据库切换
默认使用 **SQLite**，适合开发和轻量级部署。如需切换到 **PostgreSQL** 或 **MySQL**，请在 `AcademicHub/settings.py` 中修改 `DATABASES` 配置，并安装相应的 Python 驱动 (如 `psycopg2` 或 `mysqlclient`)。

<h2 id="contributing">🤝 贡献</h2>

欢迎提交 Issue 和 Pull Request！

1.  Fork 本仓库
2.  新建分支 (`git checkout -b feature/AmazingFeature`)
3.  提交更改 (`git commit -m 'Add some AmazingFeature'`)
4.  推送到分支 (`git push origin feature/AmazingFeature`)
5.  提交 Pull Request

<h2 id="license">📄 许可证</h2>

本项目基于 Apache License 2.0 许可证开源。详情请参阅 [LICENSE](LICENSE) 文件。

---

<div align="center">
  <p>Made with ❤️ by Skyler-Luo</p>
</div>

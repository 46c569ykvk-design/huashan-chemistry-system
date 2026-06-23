# 花山岩画化学课程资源与实验探究管理系统 V1.0

本系统基于 Flask + SQLite，用于高中化学教学与花山岩画地方文化资源融合课程建设，支持课程资源管理、知识卡片、实验任务、实验记录、学生作品、评价量表、视频拓展资料和统计导出。

## 技术栈

- 后端：Flask、Flask-SQLAlchemy、Werkzeug
- 数据库：SQLite
- 前端：HTML、Bootstrap、JavaScript、Chart.js
- 导出：openpyxl
- 部署：Gunicorn，可部署到 Render Web Service

## 本地安装与运行

```powershell
cd C:\Users\luojingquan\Desktop\huashanyanhua\huashan_chemistry_system
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python init_db.py
python app.py
```

访问：

```text
http://127.0.0.1:5000
```

## 默认测试账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | admin | admin123 |
| 教师 | teacher | teacher123 |
| 学生 | student | student123 |

重要：部署到公网后，必须尽快登录系统修改默认账号密码，尤其是管理员密码。

## 数据库初始化

执行以下命令可重复初始化：

```powershell
python init_db.py
```

初始化脚本是兼容式、增量式的：

- 数据库表不存在时自动创建。
- `course_resources` 表缺少 `source_url`、`source_name`、`resource_type` 字段时自动迁移。
- 默认账号不存在时才创建，不会重复创建同名用户。
- 花山岩画课程资源不存在同名标题时才插入。
- `uploads/resources` 中缺少内置 Markdown 文件时自动生成。

## 上传文件说明

- 普通上传文件保存到 `uploads/`。
- 课程资源文件保存到 `uploads/resources/`。
- 资源详情页会区分本地文件和外部链接。
- 本地文件显示下载按钮；图片、PDF、Markdown/TXT 支持预览。
- 外部链接显示“访问外部资源”按钮。
- 如果部署平台重启后上传文件丢失，页面会显示“文件暂不可用，请重新上传”，不会报错。

## 部署到 Render

### 1. 上传到 GitHub

在项目根目录执行：

```bash
git init
git add .
git commit -m "Deploy Huashan chemistry system"
git branch -M main
git remote add origin https://github.com/你的用户名/你的仓库名.git
git push -u origin main
```

如果仓库已经存在，只需要提交并推送最新代码。

### 2. 在 Render 创建 Web Service

1. 登录 Render。
2. 点击 New，选择 Web Service。
3. 连接你的 GitHub 仓库。
4. 选择项目根目录为本 Flask 项目目录。
5. Environment 选择 Python。

### 3. Render 配置

Build Command：

```bash
pip install -r requirements.txt
```

Start Command：

```bash
gunicorn app:app
```

本项目也提供了 `Procfile`：

```text
web: gunicorn app:app
```

Python 版本由 `runtime.txt` 指定：

```text
python-3.11.9
```

### 4. 环境变量

在 Render 的 Environment Variables 中设置：

```text
SECRET_KEY=一个随机复杂字符串
FLASK_ENV=production
```

`SECRET_KEY` 不要使用默认值，建议使用随机长字符串。

### 5. 部署后访问

Render 部署成功后会提供一个公网网址，例如：

```text
https://your-service-name.onrender.com
```

打开该网址即可访问系统登录页。

### 6. 部署后登录与安全

部署后可先使用默认测试账号登录：

```text
admin / admin123
teacher / teacher123
student / student123
```

登录后必须尽快修改默认管理员密码，并根据需要修改教师和学生测试账号密码。

### 7. 免费环境存储限制

当前项目为便于部署，仍使用 SQLite 和本地 `uploads/` 文件夹。Render 免费部署环境中的文件系统可能不是长期持久化存储，服务重启或重新部署后，SQLite 数据库和上传文件可能丢失。

如果要正式长期使用，建议后续升级为：

- PostgreSQL 数据库。
- 对象存储保存上传文件，例如 S3、Cloudinary 或其他云存储。

## 常用功能

- 用户注册、登录、退出、密码修改和角色权限控制。
- 课程资源新增、编辑、删除、查询、下载、预览和外部来源访问。
- 化学知识卡片管理。
- 实验任务发布与实验记录提交。
- 学生作品上传、教师评价和优秀作品展示。
- 评价量表与评价统计。
- 视频二维码与拓展资料。
- Excel 报表导出。

## 部署失败时检查

如果 Render 部署失败，优先检查：

- Build Logs：依赖是否安装成功，`requirements.txt` 是否完整。
- Deploy Logs：`gunicorn app:app` 是否能导入 Flask 应用。
- Environment Variables：是否设置 `SECRET_KEY`。
- 数据库日志：`database/` 目录是否能创建，SQLite 文件是否能写入。
- 上传目录日志：`uploads/resources/` 是否能自动创建。
- Python 版本：`runtime.txt` 是否被正确识别。

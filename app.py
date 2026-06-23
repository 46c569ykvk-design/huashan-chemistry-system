import json
import os
import re
import uuid
from datetime import datetime
from io import BytesIO
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    session,
    url_for,
)
from openpyxl import Workbook
from werkzeug.utils import secure_filename

load_dotenv()

from config import Config
from init_db import init_database
from models import (
    CourseResource,
    EvaluationRubric,
    EvaluationScore,
    ExperimentRecord,
    ExperimentTask,
    KnowledgeCard,
    OperationLog,
    StudentWork,
    SystemSetting,
    User,
    VideoResource,
    db,
)


RESOURCE_CATEGORIES = [
    "花山岩画图片",
    "课程标准截图",
    "教学课件",
    "学习单",
    "实验视频",
    "阅读资料",
    "二维码资源",
    "学生成果图片",
]
WORK_TYPES = ["学习单", "实验报告", "手抄报", "课程海报", "实验照片", "讲解视频", "小组汇报PPT"]
RUBRIC_DIMENSIONS = [
    "化学知识理解",
    "实验探究能力",
    "数据分析能力",
    "文化理解能力",
    "小组合作能力",
    "作品表达能力",
    "创新意识",
    "安全规范意识",
]


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.config["DATABASE_DIR"], exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["RESOURCE_UPLOAD_FOLDER"], exist_ok=True)
    db.init_app(app)
    init_database(app, verbose=False)

    @app.context_processor
    def inject_globals():
        return {
            "system_name": app.config["SYSTEM_NAME"],
            "current_user": get_current_user(),
            "now": datetime.now(),
        }

    register_routes(app)
    return app


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not get_current_user():
            flash("请先登录系统。", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapper


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user or user.role not in roles:
                flash("当前账号没有执行该操作的权限。", "danger")
                return redirect(url_for("dashboard"))
            return view(*args, **kwargs)

        return wrapper

    return decorator


def log_action(action, target_type="", target_id=None, detail=""):
    user = get_current_user()
    db.session.add(
        OperationLog(
            user_id=user.id if user else None,
            action=action,
            target_type=target_type,
            target_id=target_id,
            detail=detail,
        )
    )


def save_upload(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    original = secure_filename(file_storage.filename)
    ext = os.path.splitext(original)[1]
    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
    file_storage.save(os.path.join(Config.UPLOAD_FOLDER, filename))
    return filename


def save_resource_upload(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    original = secure_filename(file_storage.filename)
    ext = os.path.splitext(original)[1]
    name = os.path.splitext(original)[0] or "resource"
    filename = f"{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:6]}{ext}"
    os.makedirs(Config.RESOURCE_UPLOAD_FOLDER, exist_ok=True)
    file_storage.save(os.path.join(Config.RESOURCE_UPLOAD_FOLDER, filename))
    return f"uploads/resources/{filename}"


def resource_filename(file_path):
    if not file_path:
        return ""
    normalized = file_path.replace("\\", "/").strip()
    prefix = "uploads/resources/"
    if normalized.startswith(prefix):
        return normalized[len(prefix):]
    if normalized.startswith("resources/"):
        return normalized[len("resources/"):]
    return os.path.basename(normalized)


def resource_disk_path(file_path):
    filename = resource_filename(file_path)
    if not filename:
        return None
    candidate = os.path.abspath(os.path.join(Config.RESOURCE_UPLOAD_FOLDER, filename))
    resource_root = os.path.abspath(Config.RESOURCE_UPLOAD_FOLDER)
    if not candidate.startswith(resource_root):
        return None
    if os.path.exists(candidate):
        return candidate
    legacy = os.path.abspath(os.path.join(Config.UPLOAD_FOLDER, filename))
    if os.path.exists(legacy):
        return legacy
    return candidate


def resource_preview(item):
    if not item.file_path:
        return {"kind": "none"}
    filename = resource_filename(item.file_path)
    ext = os.path.splitext(filename)[1].lower()
    disk_path = resource_disk_path(item.file_path)
    if not disk_path or not os.path.exists(disk_path):
        return {"kind": "missing", "filename": filename}
    if ext in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
        return {"kind": "image", "url": url_for("resource_uploaded_file", filename=filename)}
    if ext == ".pdf":
        return {"kind": "pdf", "url": url_for("resource_uploaded_file", filename=filename)}
    if ext in {".txt", ".md"}:
        with open(disk_path, "r", encoding="utf-8", errors="replace") as handle:
            return {"kind": "text", "text": handle.read(2000), "filename": filename}
    return {"kind": "download_only", "filename": filename}


def parse_datetime(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M")
    except ValueError:
        return None


def parse_numbers(text):
    if not text:
        return []
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", text)]


def summarize_numbers(raw_data):
    nums = parse_numbers(raw_data)
    if not nums:
        return ""
    avg = sum(nums) / len(nums)
    deviations = [abs(x - avg) for x in nums]
    max_error = max(deviations) / avg * 100 if avg else 0
    return f"系统自动分析：共识别 {len(nums)} 个数值，平均值 {avg:.2f}，最大相对偏差 {max_error:.2f}%。"


def fill_from_form(obj, fields):
    for field in fields:
        value = request.form.get(field)
        if field in {"is_recommended", "is_showcase"}:
            value = field in request.form
        setattr(obj, field, value)


def register_routes(app):
    @app.route("/")
    def index():
        return redirect(url_for("dashboard" if get_current_user() else "login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = User.query.filter_by(username=request.form["username"].strip()).first()
            if user and user.status == "active" and user.check_password(request.form["password"]):
                session["user_id"] = user.id
                user.last_login = datetime.utcnow()
                log_action("登录系统", "users", user.id, user.username)
                db.session.commit()
                flash("登录成功，欢迎进入花山岩画化学课程系统。", "success")
                return redirect(url_for("dashboard"))
            flash("用户名、密码或账号状态不正确。", "danger")
        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form["username"].strip()
            if User.query.filter_by(username=username).first():
                flash("用户名已存在，请更换。", "warning")
                return redirect(url_for("register"))
            user = User(
                username=username,
                real_name=request.form.get("real_name") or username,
                role=request.form.get("role", "student"),
                class_name=request.form.get("class_name"),
                email=request.form.get("email"),
                status="active",
            )
            user.set_password(request.form["password"])
            db.session.add(user)
            log_action("注册账号", "users", None, username)
            db.session.commit()
            flash("注册成功，请登录。", "success")
            return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/logout")
    @login_required
    def logout():
        log_action("退出系统")
        db.session.commit()
        session.clear()
        flash("已安全退出。", "info")
        return redirect(url_for("login"))

    @app.route("/password", methods=["POST"])
    @login_required
    def change_password():
        user = get_current_user()
        if not user.check_password(request.form.get("old_password", "")):
            flash("原密码不正确。", "danger")
            return redirect(url_for("settings"))
        user.set_password(request.form["new_password"])
        log_action("修改密码", "users", user.id)
        db.session.commit()
        flash("密码已更新。", "success")
        return redirect(url_for("settings"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        user = get_current_user()
        if user.role == "student":
            stats = {
                "可学习资源": CourseResource.query.count(),
                "知识卡片": KnowledgeCard.query.count(),
                "可参与实验": ExperimentTask.query.filter_by(status="published").count(),
                "我的实验记录": ExperimentRecord.query.filter_by(student_id=user.id).count(),
                "我的作品": StudentWork.query.filter_by(student_id=user.id).count(),
            }
            dashboard_title = "我的花山岩画化学学习空间"
            dashboard_text = "查看课程资源和知识卡片，提交实验记录，上传学习作品，并查看教师评价反馈。"
            quick_actions = [
                {"label": "浏览课程资源", "endpoint": "resources"},
                {"label": "查看实验任务", "endpoint": "experiments"},
                {"label": "提交学生作品", "endpoint": "work_upload"},
                {"label": "查看我的评价", "endpoint": "evaluation"},
            ]
            recent_left_title = "我的实验记录"
            recent_left = ExperimentRecord.query.filter_by(student_id=user.id).order_by(ExperimentRecord.created_at.desc()).limit(6).all()
            recent_right_title = "我的学生作品"
            recent_right = StudentWork.query.filter_by(student_id=user.id).order_by(StudentWork.created_at.desc()).limit(6).all()
        elif user.role == "teacher":
            stats = {
                "课程资源": CourseResource.query.count(),
                "知识卡片": KnowledgeCard.query.count(),
                "已发布实验": ExperimentTask.query.filter_by(publisher_id=user.id).count(),
                "学生提交记录": ExperimentRecord.query.count(),
                "待评价作品": StudentWork.query.filter(StudentWork.score.is_(None)).count(),
            }
            dashboard_title = "教师课程建设与实验评价工作台"
            dashboard_text = "上传课程资源，建设知识卡片，发布实验探究任务，批注学生记录并完成作品评价。"
            quick_actions = [
                {"label": "新增课程资源", "endpoint": "resource_add"},
                {"label": "新增知识卡片", "endpoint": "knowledge_add"},
                {"label": "发布实验任务", "endpoint": "experiment_add"},
                {"label": "评价学生作品", "endpoint": "works"},
            ]
            recent_left_title = "最近上传资源"
            recent_left = CourseResource.query.order_by(CourseResource.created_at.desc()).limit(6).all()
            recent_right_title = "最近发布实验任务"
            recent_right = ExperimentTask.query.order_by(ExperimentTask.created_at.desc()).limit(6).all()
        else:
            stats = {
                "系统用户": User.query.count(),
                "课程资源": CourseResource.query.count(),
                "知识卡片": KnowledgeCard.query.count(),
                "实验任务": ExperimentTask.query.count(),
                "待评价作品": StudentWork.query.filter(StudentWork.score.is_(None)).count(),
            }
            dashboard_title = "管理员综合管理控制台"
            dashboard_text = "管理用户、课程资源、实验任务、学生作品、评价量表、系统设置和教学成果导出。"
            quick_actions = [
                {"label": "用户管理", "endpoint": "users"},
                {"label": "课程资源", "endpoint": "resources"},
                {"label": "评价量表", "endpoint": "evaluation_rubrics"},
                {"label": "统计导出", "endpoint": "reports"},
            ]
            recent_left_title = "最近上传资源"
            recent_left = CourseResource.query.order_by(CourseResource.created_at.desc()).limit(6).all()
            recent_right_title = "最近发布实验任务"
            recent_right = ExperimentTask.query.order_by(ExperimentTask.created_at.desc()).limit(6).all()
        recent_resources = CourseResource.query.order_by(CourseResource.created_at.desc()).limit(6).all()
        recent_tasks = ExperimentTask.query.order_by(ExperimentTask.created_at.desc()).limit(6).all()
        return render_template(
            "dashboard.html",
            stats=stats,
            dashboard_title=dashboard_title,
            dashboard_text=dashboard_text,
            quick_actions=quick_actions,
            recent_left_title=recent_left_title,
            recent_left=recent_left,
            recent_right_title=recent_right_title,
            recent_right=recent_right,
            recent_resources=recent_resources,
            recent_tasks=recent_tasks,
        )

    @app.route("/users", methods=["GET", "POST"])
    @login_required
    @role_required("admin")
    def users():
        if request.method == "POST":
            user = User(
                username=request.form["username"].strip(),
                real_name=request.form.get("real_name") or request.form["username"],
                role=request.form.get("role", "student"),
                class_name=request.form.get("class_name"),
                email=request.form.get("email"),
                status=request.form.get("status", "active"),
            )
            user.set_password(request.form.get("password") or "123456")
            db.session.add(user)
            log_action("新增用户", "users", None, user.username)
            db.session.commit()
            flash("用户已新增。", "success")
            return redirect(url_for("users"))
        return render_template("users.html", users=User.query.order_by(User.id).all())

    @app.route("/users/<int:user_id>/edit", methods=["POST"])
    @login_required
    @role_required("admin")
    def edit_user(user_id):
        user = db.get_or_404(User, user_id)
        user.real_name = request.form.get("real_name")
        user.role = request.form.get("role")
        user.class_name = request.form.get("class_name")
        user.email = request.form.get("email")
        user.status = request.form.get("status")
        if request.form.get("password"):
            user.set_password(request.form["password"])
        log_action("编辑用户", "users", user.id, user.username)
        db.session.commit()
        flash("用户信息已更新。", "success")
        return redirect(url_for("users"))

    @app.route("/users/<int:user_id>/delete", methods=["POST"])
    @login_required
    @role_required("admin")
    def delete_user(user_id):
        user = db.get_or_404(User, user_id)
        if user.id == get_current_user().id:
            flash("不能删除当前登录账号。", "warning")
        else:
            user.status = "disabled"
            log_action("停用用户", "users", user.id, user.username)
            db.session.commit()
            flash("用户已停用。", "success")
        return redirect(url_for("users"))

    @app.route("/resources")
    @login_required
    def resources():
        q = request.args.get("q", "").strip()
        query = CourseResource.query
        if q:
            like = f"%{q}%"
            query = query.filter(
                db.or_(
                    CourseResource.title.like(like),
                    CourseResource.category.like(like),
                    CourseResource.keywords.like(like),
                    CourseResource.grade_level.like(like),
                    CourseResource.chapter.like(like),
                    CourseResource.source_name.like(like),
                )
            )
        return render_template(
            "resources.html",
            resources=query.order_by(CourseResource.created_at.desc()).all(),
            categories=RESOURCE_CATEGORIES,
            q=q,
        )

    @app.route("/resources/add", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def resource_add():
        if request.method == "POST":
            item = CourseResource(uploader_id=get_current_user().id)
            fill_from_form(
                item,
                [
                    "title",
                    "category",
                    "keywords",
                    "grade_level",
                    "chapter",
                    "description",
                    "source_url",
                    "source_name",
                    "resource_type",
                    "is_recommended",
                ],
            )
            item.file_path = save_resource_upload(request.files.get("file"))
            if item.file_path:
                item.resource_type = "local"
            elif item.source_url:
                item.resource_type = "external"
            db.session.add(item)
            db.session.flush()
            log_action("新增课程资源", "course_resources", item.id, item.title)
            db.session.commit()
            flash("课程资源已保存。", "success")
            return redirect(url_for("resources"))
        return render_template("resource_form.html", item=None, categories=RESOURCE_CATEGORIES)

    @app.route("/resources/detail/<int:item_id>")
    @login_required
    def resource_detail(item_id):
        item = db.get_or_404(CourseResource, item_id)
        return render_template("resource_detail.html", item=item, preview=resource_preview(item))

    @app.route("/resources/<int:item_id>/edit", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def resource_edit(item_id):
        item = db.get_or_404(CourseResource, item_id)
        if request.method == "POST":
            fill_from_form(
                item,
                [
                    "title",
                    "category",
                    "keywords",
                    "grade_level",
                    "chapter",
                    "description",
                    "source_url",
                    "source_name",
                    "resource_type",
                    "is_recommended",
                ],
            )
            new_file = save_resource_upload(request.files.get("file"))
            if new_file:
                item.file_path = new_file
                item.resource_type = "local"
            elif item.source_url and not item.file_path:
                item.resource_type = "external"
            log_action("编辑课程资源", "course_resources", item.id, item.title)
            db.session.commit()
            flash("课程资源已更新。", "success")
            return redirect(url_for("resource_detail", item_id=item.id))
        return render_template("resource_form.html", item=item, categories=RESOURCE_CATEGORIES)

    @app.route("/resources/<int:item_id>/delete", methods=["POST"])
    @login_required
    @role_required("admin", "teacher")
    def resource_delete(item_id):
        item = db.get_or_404(CourseResource, item_id)
        log_action("删除课程资源", "course_resources", item.id, item.title)
        db.session.delete(item)
        db.session.commit()
        flash("课程资源已删除。", "success")
        return redirect(url_for("resources"))

    @app.route("/resources/download/<int:item_id>")
    @app.route("/resources/<int:item_id>/download")
    @login_required
    def resource_download(item_id):
        item = db.get_or_404(CourseResource, item_id)
        if not item.file_path:
            flash("该资源没有本地附件。", "warning")
            return redirect(url_for("resource_detail", item_id=item.id))
        filename = resource_filename(item.file_path)
        disk_path = resource_disk_path(item.file_path)
        if not filename or not disk_path or not os.path.exists(disk_path):
            flash("本地文件不存在，请重新上传资源。", "warning")
            return redirect(url_for("resource_detail", item_id=item.id))
        item.download_count += 1
        log_action("下载课程资源", "course_resources", item.id, item.title)
        db.session.commit()
        return send_from_directory(os.path.dirname(disk_path), os.path.basename(disk_path), as_attachment=True)

    @app.route("/resources/source/<int:item_id>")
    @login_required
    def resource_source(item_id):
        item = db.get_or_404(CourseResource, item_id)
        if not item.source_url:
            flash("该资源没有配置外部来源链接。", "warning")
            return redirect(url_for("resource_detail", item_id=item.id))
        target_url = item.source_url.strip()
        if not target_url.startswith(("http://", "https://")):
            target_url = "https://" + target_url
        log_action("访问课程资源来源", "course_resources", item.id, item.title)
        db.session.commit()
        return redirect(target_url)

    @app.route("/uploads/resources/<path:filename>")
    @login_required
    def resource_uploaded_file(filename):
        return send_from_directory(Config.RESOURCE_UPLOAD_FOLDER, filename)

    @app.route("/uploads/<path:filename>")
    @login_required
    def uploaded_file(filename):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)

    @app.route("/knowledge")
    @login_required
    def knowledge():
        q = request.args.get("q", "").strip()
        query = KnowledgeCard.query
        if q:
            like = f"%{q}%"
            query = query.filter(db.or_(KnowledgeCard.title.like(like), KnowledgeCard.keywords.like(like)))
        return render_template("knowledge.html", cards=query.order_by(KnowledgeCard.created_at.desc()).all(), q=q)

    @app.route("/knowledge/add", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def knowledge_add():
        if request.method == "POST":
            card = KnowledgeCard(creator_id=get_current_user().id)
            fill_from_form(
                card,
                [
                    "title",
                    "chemistry_point",
                    "cultural_context",
                    "principle_explanation",
                    "related_experiment",
                    "teaching_suggestion",
                    "keywords",
                ],
            )
            card.image_path = save_upload(request.files.get("image"))
            db.session.add(card)
            db.session.flush()
            log_action("新增知识卡片", "knowledge_cards", card.id, card.title)
            db.session.commit()
            flash("知识卡片已保存。", "success")
            return redirect(url_for("knowledge"))
        return render_template("knowledge_form.html", item=None)

    @app.route("/knowledge/detail/<int:item_id>")
    @login_required
    def knowledge_detail(item_id):
        return render_template("knowledge_detail.html", item=db.get_or_404(KnowledgeCard, item_id))

    @app.route("/knowledge/<int:item_id>/edit", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def knowledge_edit(item_id):
        card = db.get_or_404(KnowledgeCard, item_id)
        if request.method == "POST":
            fill_from_form(
                card,
                [
                    "title",
                    "chemistry_point",
                    "cultural_context",
                    "principle_explanation",
                    "related_experiment",
                    "teaching_suggestion",
                    "keywords",
                ],
            )
            image = save_upload(request.files.get("image"))
            if image:
                card.image_path = image
            log_action("编辑知识卡片", "knowledge_cards", card.id, card.title)
            db.session.commit()
            flash("知识卡片已更新。", "success")
            return redirect(url_for("knowledge_detail", item_id=card.id))
        return render_template("knowledge_form.html", item=card)

    @app.route("/knowledge/<int:item_id>/delete", methods=["POST"])
    @login_required
    @role_required("admin", "teacher")
    def knowledge_delete(item_id):
        card = db.get_or_404(KnowledgeCard, item_id)
        log_action("删除知识卡片", "knowledge_cards", card.id, card.title)
        db.session.delete(card)
        db.session.commit()
        flash("知识卡片已删除。", "success")
        return redirect(url_for("knowledge"))

    @app.route("/experiments")
    @login_required
    def experiments():
        q = request.args.get("q", "").strip()
        query = ExperimentTask.query
        if q:
            like = f"%{q}%"
            query = query.filter(db.or_(ExperimentTask.title.like(like), ExperimentTask.theme.like(like)))
        return render_template("experiments.html", tasks=query.order_by(ExperimentTask.created_at.desc()).all(), q=q)

    @app.route("/experiments/add", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def experiment_add():
        if request.method == "POST":
            task = ExperimentTask(publisher_id=get_current_user().id)
            fill_from_form(
                task,
                [
                    "title",
                    "theme",
                    "objective",
                    "principle",
                    "materials",
                    "steps",
                    "safety_notice",
                    "questions",
                    "submit_requirement",
                    "status",
                ],
            )
            task.deadline = parse_datetime(request.form.get("deadline"))
            db.session.add(task)
            db.session.flush()
            log_action("发布实验任务", "experiment_tasks", task.id, task.title)
            db.session.commit()
            flash("实验任务已发布。", "success")
            return redirect(url_for("experiments"))
        return render_template("experiment_form.html", item=None)

    @app.route("/experiments/detail/<int:item_id>")
    @login_required
    def experiment_detail(item_id):
        task = db.get_or_404(ExperimentTask, item_id)
        records = ExperimentRecord.query.filter_by(task_id=task.id).order_by(ExperimentRecord.created_at.desc()).all()
        return render_template("experiment_detail.html", item=task, records=records)

    @app.route("/experiments/<int:item_id>/edit", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def experiment_edit(item_id):
        task = db.get_or_404(ExperimentTask, item_id)
        if request.method == "POST":
            fill_from_form(
                task,
                [
                    "title",
                    "theme",
                    "objective",
                    "principle",
                    "materials",
                    "steps",
                    "safety_notice",
                    "questions",
                    "submit_requirement",
                    "status",
                ],
            )
            task.deadline = parse_datetime(request.form.get("deadline"))
            log_action("编辑实验任务", "experiment_tasks", task.id, task.title)
            db.session.commit()
            flash("实验任务已更新。", "success")
            return redirect(url_for("experiment_detail", item_id=task.id))
        return render_template("experiment_form.html", item=task)

    @app.route("/experiments/<int:item_id>/delete", methods=["POST"])
    @login_required
    @role_required("admin", "teacher")
    def experiment_delete(item_id):
        task = db.get_or_404(ExperimentTask, item_id)
        log_action("删除实验任务", "experiment_tasks", task.id, task.title)
        db.session.delete(task)
        db.session.commit()
        flash("实验任务已删除。", "success")
        return redirect(url_for("experiments"))

    @app.route("/experiments/submit/<int:item_id>", methods=["GET", "POST"])
    @login_required
    def experiment_submit(item_id):
        task = db.get_or_404(ExperimentTask, item_id)
        if request.method == "POST":
            record = ExperimentRecord(task_id=task.id, student_id=get_current_user().id)
            fill_from_form(
                record,
                [
                    "group_name",
                    "phenomenon",
                    "raw_data",
                    "data_analysis",
                    "error_analysis",
                    "conclusion",
                    "reflection",
                ],
            )
            auto = summarize_numbers(record.raw_data)
            if auto and auto not in (record.data_analysis or ""):
                record.data_analysis = ((record.data_analysis or "") + "\n" + auto).strip()
            record.image_path = save_upload(request.files.get("image"))
            db.session.add(record)
            db.session.flush()
            log_action("提交实验记录", "experiment_records", record.id, task.title)
            db.session.commit()
            flash("实验记录已提交，教师可进行批注与评分。", "success")
            return redirect(url_for("records"))
        return render_template("record_form.html", task=task)

    @app.route("/records")
    @login_required
    def records():
        user = get_current_user()
        query = ExperimentRecord.query
        if user.role == "student":
            query = query.filter_by(student_id=user.id)
        return render_template("records.html", records=query.order_by(ExperimentRecord.created_at.desc()).all())

    @app.route("/records/review/<int:item_id>", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def record_review(item_id):
        record = db.get_or_404(ExperimentRecord, item_id)
        if request.method == "POST":
            record.teacher_comment = request.form.get("teacher_comment")
            record.score = float(request.form.get("score") or 0)
            log_action("评价实验记录", "experiment_records", record.id, record.task.title)
            db.session.commit()
            flash("实验记录评价已保存。", "success")
            return redirect(url_for("records"))
        return render_template("record_review.html", item=record)

    @app.route("/works")
    @login_required
    def works():
        user = get_current_user()
        query = StudentWork.query
        if user.role == "student":
            query = query.filter_by(student_id=user.id)
        return render_template("works.html", works=query.order_by(StudentWork.created_at.desc()).all())

    @app.route("/works/upload", methods=["GET", "POST"])
    @login_required
    def work_upload():
        if request.method == "POST":
            work = StudentWork(student_id=get_current_user().id)
            fill_from_form(work, ["title", "work_type", "group_name", "description"])
            work.task_id = int(request.form["task_id"]) if request.form.get("task_id") else None
            work.file_path = save_upload(request.files.get("file"))
            db.session.add(work)
            db.session.flush()
            log_action("上传学生作品", "student_works", work.id, work.title)
            db.session.commit()
            flash("学生作品已上传。", "success")
            return redirect(url_for("works"))
        return render_template("work_form.html", item=None, tasks=ExperimentTask.query.all(), work_types=WORK_TYPES)

    @app.route("/works/detail/<int:item_id>")
    @login_required
    def work_detail(item_id):
        work = db.get_or_404(StudentWork, item_id)
        scores = EvaluationScore.query.filter_by(work_id=work.id).all()
        return render_template("work_detail.html", item=work, scores=scores)

    @app.route("/works/<int:item_id>/edit", methods=["GET", "POST"])
    @login_required
    def work_edit(item_id):
        work = db.get_or_404(StudentWork, item_id)
        user = get_current_user()
        if user.role == "student" and work.student_id != user.id:
            flash("只能编辑自己的作品。", "danger")
            return redirect(url_for("works"))
        if request.method == "POST":
            fill_from_form(work, ["title", "work_type", "group_name", "description"])
            work.task_id = int(request.form["task_id"]) if request.form.get("task_id") else None
            file_path = save_upload(request.files.get("file"))
            if file_path:
                work.file_path = file_path
            log_action("编辑学生作品", "student_works", work.id, work.title)
            db.session.commit()
            flash("作品已更新。", "success")
            return redirect(url_for("work_detail", item_id=work.id))
        return render_template("work_form.html", item=work, tasks=ExperimentTask.query.all(), work_types=WORK_TYPES)

    @app.route("/works/review/<int:item_id>", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def work_review(item_id):
        work = db.get_or_404(StudentWork, item_id)
        rubrics = EvaluationRubric.query.order_by(EvaluationRubric.id).all()
        if request.method == "POST":
            work.teacher_comment = request.form.get("teacher_comment")
            work.score = float(request.form.get("score") or 0)
            work.is_showcase = "is_showcase" in request.form
            EvaluationScore.query.filter_by(work_id=work.id).delete()
            for rubric in rubrics:
                score_value = request.form.get(f"rubric_{rubric.id}")
                if score_value:
                    db.session.add(
                        EvaluationScore(
                            work_id=work.id,
                            rubric_id=rubric.id,
                            student_id=work.student_id,
                            score=float(score_value),
                            comment=request.form.get(f"comment_{rubric.id}"),
                            evaluator_id=get_current_user().id,
                        )
                    )
            log_action("评价学生作品", "student_works", work.id, work.title)
            db.session.commit()
            flash("作品评价已保存。", "success")
            return redirect(url_for("work_detail", item_id=work.id))
        return render_template("work_review.html", item=work, rubrics=rubrics)

    @app.route("/works/<int:item_id>/delete", methods=["POST"])
    @login_required
    def work_delete(item_id):
        work = db.get_or_404(StudentWork, item_id)
        user = get_current_user()
        if user.role == "student" and work.student_id != user.id:
            flash("只能删除自己的作品。", "danger")
            return redirect(url_for("works"))
        EvaluationScore.query.filter_by(work_id=work.id).delete()
        log_action("删除学生作品", "student_works", work.id, work.title)
        db.session.delete(work)
        db.session.commit()
        flash("作品已删除。", "success")
        return redirect(url_for("works"))

    @app.route("/works/showcase")
    @login_required
    def works_showcase():
        works = StudentWork.query.filter_by(is_showcase=True).order_by(StudentWork.score.desc()).all()
        return render_template("showcase.html", works=works)

    @app.route("/evaluation")
    @login_required
    def evaluation():
        user = get_current_user()
        rubrics = EvaluationRubric.query.count()
        if user.role == "student":
            scores = EvaluationScore.query.filter_by(student_id=user.id).count()
            avg_score = db.session.query(db.func.avg(EvaluationScore.score)).filter(EvaluationScore.student_id == user.id).scalar() or 0
        else:
            scores = EvaluationScore.query.count()
            avg_score = db.session.query(db.func.avg(EvaluationScore.score)).scalar() or 0
        return render_template("evaluation.html", rubrics=rubrics, scores=scores, avg_score=avg_score)

    @app.route("/evaluation/rubrics", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def evaluation_rubrics():
        if request.method == "POST":
            rubric = EvaluationRubric(
                rubric_name=request.form["rubric_name"],
                dimension=request.form["dimension"],
                description=request.form.get("description"),
                max_score=float(request.form.get("max_score") or 10),
                creator_id=get_current_user().id,
            )
            db.session.add(rubric)
            db.session.flush()
            log_action("新增评价量表", "evaluation_rubrics", rubric.id, rubric.rubric_name)
            db.session.commit()
            flash("评价量表已保存。", "success")
            return redirect(url_for("evaluation_rubrics"))
        return render_template(
            "rubrics.html",
            rubrics=EvaluationRubric.query.order_by(EvaluationRubric.id).all(),
            dimensions=RUBRIC_DIMENSIONS,
        )

    @app.route("/evaluation/rubrics/<int:item_id>/delete", methods=["POST"])
    @login_required
    @role_required("admin", "teacher")
    def rubric_delete(item_id):
        rubric = db.get_or_404(EvaluationRubric, item_id)
        db.session.delete(rubric)
        log_action("删除评价量表", "evaluation_rubrics", rubric.id, rubric.rubric_name)
        db.session.commit()
        flash("评价量表已删除。", "success")
        return redirect(url_for("evaluation_rubrics"))

    @app.route("/evaluation/statistics")
    @login_required
    def evaluation_statistics():
        user = get_current_user()
        score_query = db.session.query(
            EvaluationRubric.dimension,
            db.func.avg(EvaluationScore.score).label("avg_score"),
            db.func.count(EvaluationScore.id).label("count_score"),
        ).join(EvaluationScore, EvaluationScore.rubric_id == EvaluationRubric.id)
        if user.role == "student":
            score_query = score_query.filter(EvaluationScore.student_id == user.id)
        rows = (
            score_query
            .group_by(EvaluationRubric.dimension)
            .all()
        )
        return render_template("statistics.html", rows=rows)

    @app.route("/videos")
    @login_required
    def videos():
        return render_template("videos.html", videos=VideoResource.query.order_by(VideoResource.created_at.desc()).all())

    @app.route("/videos/<int:item_id>/open")
    @login_required
    def video_open(item_id):
        video = db.get_or_404(VideoResource, item_id)
        if not video.video_url:
            flash("该拓展资料没有配置链接。", "warning")
            return redirect(url_for("videos"))
        target_url = video.video_url.strip()
        if not target_url.startswith(("http://", "https://")):
            target_url = "https://" + target_url
        log_action("打开拓展资料链接", "video_resources", video.id, video.title)
        db.session.commit()
        return redirect(target_url)

    @app.route("/videos/add", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def video_add():
        if request.method == "POST":
            video = VideoResource(
                title=request.form["title"],
                resource_type=request.form.get("resource_type"),
                video_url=request.form.get("video_url"),
                qr_code_path=save_upload(request.files.get("qr_code")),
                description=request.form.get("description"),
                related_module=request.form.get("related_module"),
                creator_id=get_current_user().id,
            )
            db.session.add(video)
            db.session.flush()
            log_action("新增视频二维码资源", "video_resources", video.id, video.title)
            db.session.commit()
            flash("拓展资源已保存。", "success")
            return redirect(url_for("videos"))
        return render_template("video_form.html", item=None)

    @app.route("/videos/<int:item_id>/edit", methods=["GET", "POST"])
    @login_required
    @role_required("admin", "teacher")
    def video_edit(item_id):
        video = db.get_or_404(VideoResource, item_id)
        if request.method == "POST":
            fill_from_form(video, ["title", "resource_type", "video_url", "description", "related_module"])
            qr = save_upload(request.files.get("qr_code"))
            if qr:
                video.qr_code_path = qr
            log_action("编辑视频二维码资源", "video_resources", video.id, video.title)
            db.session.commit()
            flash("拓展资源已更新。", "success")
            return redirect(url_for("videos"))
        return render_template("video_form.html", item=video)

    @app.route("/videos/<int:item_id>/delete", methods=["POST"])
    @login_required
    @role_required("admin", "teacher")
    def video_delete(item_id):
        video = db.get_or_404(VideoResource, item_id)
        db.session.delete(video)
        log_action("删除视频二维码资源", "video_resources", video.id, video.title)
        db.session.commit()
        flash("拓展资源已删除。", "success")
        return redirect(url_for("videos"))

    @app.route("/reports")
    @login_required
    @role_required("admin", "teacher")
    def reports():
        data = {
            "资源建设数量": CourseResource.query.count(),
            "实验任务数量": ExperimentTask.query.count(),
            "实验记录数量": ExperimentRecord.query.count(),
            "学生作品数量": StudentWork.query.count(),
            "优秀作品数量": StudentWork.query.filter_by(is_showcase=True).count(),
            "评价记录数量": EvaluationScore.query.count(),
        }
        return render_template("reports.html", data=data)

    @app.route("/reports/export/<kind>")
    @login_required
    @role_required("admin", "teacher")
    def report_export(kind):
        wb = Workbook()
        ws = wb.active
        mapping = {
            "resources": ("课程资源清单", ["标题", "分类", "关键词", "适用年级", "章节", "资源类型", "来源名称", "来源链接", "本地文件", "上传人", "下载次数"], CourseResource.query.all()),
            "experiments": ("实验任务完成情况", ["实验名称", "主题", "发布教师", "提交记录数", "截止时间"], ExperimentTask.query.all()),
            "works": ("学生作品列表", ["标题", "类型", "学生", "小组", "分数", "是否展示"], StudentWork.query.all()),
            "scores": ("评价结果表", ["作品", "评价维度", "学生", "得分", "评价人", "评语"], EvaluationScore.query.all()),
        }
        title, headers, rows = mapping.get(kind, mapping["resources"])
        ws.title = title
        ws.append(headers)
        for row in rows:
            if kind == "resources":
                ws.append([
                    row.title,
                    row.category,
                    row.keywords,
                    row.grade_level,
                    row.chapter,
                    "本地文件" if row.file_path else ("外部链接" if row.source_url else "待上传"),
                    row.source_name,
                    row.source_url,
                    row.file_path,
                    row.uploader.real_name if row.uploader else "",
                    row.download_count,
                ])
            elif kind == "experiments":
                ws.append([row.title, row.theme, row.publisher.real_name if row.publisher else "", ExperimentRecord.query.filter_by(task_id=row.id).count(), row.deadline.strftime("%Y-%m-%d %H:%M") if row.deadline else ""])
            elif kind == "works":
                ws.append([row.title, row.work_type, row.student.real_name if row.student else "", row.group_name, row.score, "是" if row.is_showcase else "否"])
            else:
                ws.append([row.work.title if row.work else "", row.rubric.dimension if row.rubric else "", row.student.real_name if row.student else "", row.score, row.evaluator.real_name if row.evaluator else "", row.comment])
        stream = BytesIO()
        wb.save(stream)
        stream.seek(0)
        log_action("导出报表", "reports", None, kind)
        db.session.commit()
        return send_file(
            stream,
            as_attachment=True,
            download_name=f"{title}.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    @app.route("/settings", methods=["GET", "POST"])
    @login_required
    def settings():
        if request.method == "POST":
            if get_current_user().role != "admin":
                flash("只有管理员可以修改系统设置。", "danger")
                return redirect(url_for("settings"))
            for setting in SystemSetting.query.all():
                setting.setting_value = request.form.get(setting.setting_key, setting.setting_value)
            log_action("修改系统设置", "system_settings")
            db.session.commit()
            flash("系统设置已保存。", "success")
            return redirect(url_for("settings"))
        return render_template("settings.html", settings=SystemSetting.query.order_by(SystemSetting.id).all())

    @app.template_filter("date")
    def date_filter(value, fmt="%Y-%m-%d %H:%M"):
        return value.strftime(fmt) if value else ""

    @app.template_filter("json")
    def json_filter(value):
        return json.dumps(value, ensure_ascii=False)


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

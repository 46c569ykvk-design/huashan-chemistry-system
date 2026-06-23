from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    class_name = db.Column(db.String(80))
    email = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    status = db.Column(db.String(20), default="active")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def role_label(self):
        return {"admin": "管理员", "teacher": "教师", "student": "学生"}.get(self.role, self.role)


class CourseResource(db.Model):
    __tablename__ = "course_resources"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    keywords = db.Column(db.String(255))
    grade_level = db.Column(db.String(80))
    chapter = db.Column(db.String(120))
    description = db.Column(db.Text)
    file_path = db.Column(db.String(255))
    source_url = db.Column(db.String(500))
    source_name = db.Column(db.String(160))
    resource_type = db.Column(db.String(30), default="local")
    uploader_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    download_count = db.Column(db.Integer, default=0)
    is_recommended = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    uploader = db.relationship("User")


class KnowledgeCard(db.Model):
    __tablename__ = "knowledge_cards"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    chemistry_point = db.Column(db.String(200))
    cultural_context = db.Column(db.Text)
    principle_explanation = db.Column(db.Text)
    related_experiment = db.Column(db.String(200))
    teaching_suggestion = db.Column(db.Text)
    keywords = db.Column(db.String(255))
    image_path = db.Column(db.String(255))
    creator_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    creator = db.relationship("User")


class ExperimentTask(db.Model):
    __tablename__ = "experiment_tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    theme = db.Column(db.String(200))
    objective = db.Column(db.Text)
    principle = db.Column(db.Text)
    materials = db.Column(db.Text)
    steps = db.Column(db.Text)
    safety_notice = db.Column(db.Text)
    questions = db.Column(db.Text)
    submit_requirement = db.Column(db.Text)
    deadline = db.Column(db.DateTime)
    publisher_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="published")

    publisher = db.relationship("User")


class ExperimentRecord(db.Model):
    __tablename__ = "experiment_records"

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey("experiment_tasks.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    group_name = db.Column(db.String(120))
    phenomenon = db.Column(db.Text)
    raw_data = db.Column(db.Text)
    data_analysis = db.Column(db.Text)
    error_analysis = db.Column(db.Text)
    conclusion = db.Column(db.Text)
    reflection = db.Column(db.Text)
    image_path = db.Column(db.String(255))
    teacher_comment = db.Column(db.Text)
    score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    task = db.relationship("ExperimentTask")
    student = db.relationship("User")


class StudentWork(db.Model):
    __tablename__ = "student_works"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    work_type = db.Column(db.String(80), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey("experiment_tasks.id"))
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    group_name = db.Column(db.String(120))
    description = db.Column(db.Text)
    file_path = db.Column(db.String(255))
    teacher_comment = db.Column(db.Text)
    score = db.Column(db.Float)
    is_showcase = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    task = db.relationship("ExperimentTask")
    student = db.relationship("User")


class EvaluationRubric(db.Model):
    __tablename__ = "evaluation_rubrics"

    id = db.Column(db.Integer, primary_key=True)
    rubric_name = db.Column(db.String(160), nullable=False)
    dimension = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    max_score = db.Column(db.Float, default=10)
    creator_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    creator = db.relationship("User")


class EvaluationScore(db.Model):
    __tablename__ = "evaluation_scores"

    id = db.Column(db.Integer, primary_key=True)
    work_id = db.Column(db.Integer, db.ForeignKey("student_works.id"), nullable=False)
    rubric_id = db.Column(db.Integer, db.ForeignKey("evaluation_rubrics.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    score = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text)
    evaluator_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    work = db.relationship("StudentWork")
    rubric = db.relationship("EvaluationRubric")
    student = db.relationship("User", foreign_keys=[student_id])
    evaluator = db.relationship("User", foreign_keys=[evaluator_id])


class VideoResource(db.Model):
    __tablename__ = "video_resources"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    resource_type = db.Column(db.String(80))
    video_url = db.Column(db.String(500))
    qr_code_path = db.Column(db.String(255))
    description = db.Column(db.Text)
    related_module = db.Column(db.String(160))
    creator_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    creator = db.relationship("User")


class OperationLog(db.Model):
    __tablename__ = "operation_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    action = db.Column(db.String(120))
    target_type = db.Column(db.String(80))
    target_id = db.Column(db.Integer)
    detail = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User")


class SystemSetting(db.Model):
    __tablename__ = "system_settings"

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(120), unique=True, nullable=False)
    setting_value = db.Column(db.Text)
    description = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

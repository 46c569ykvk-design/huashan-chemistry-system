import os


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    DATABASE_DIR = os.path.join(BASE_DIR, "database")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(DATABASE_DIR, "huashan_chemistry.db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    RESOURCE_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "resources")
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    SYSTEM_NAME = "花山岩画化学课程资源与实验探究管理系统"

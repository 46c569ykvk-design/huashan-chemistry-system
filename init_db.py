import os
from datetime import datetime

from config import Config
from models import CourseResource, SystemSetting, User, db


RESOURCE_COLUMNS = {
    "source_url": "VARCHAR(500)",
    "source_name": "VARCHAR(160)",
    "resource_type": "VARCHAR(30) DEFAULT 'local'",
}


RESOURCE_FILES = {
    "huashan_chemistry_worksheet.md": """# 花山岩画化学课程学习单

一、情境导入：花山岩画为什么历经千年仍保持赭红色？

二、资料阅读：花山岩画红色颜料与赤铁矿、三氧化二铁有关。

三、核心问题：

1. 赤铁矿的主要成分是什么？

2. Fe2O3 为什么呈红棕色？

3. 矿物颜料比普通有机颜料更稳定的原因可能是什么？

4. 如何设计一个模拟实验比较不同颜料的耐酸性和耐水性？

四、实验记录：

实验材料：

实验步骤：

实验现象：

实验结论：

五、反思提升：从化学角度提出一条岩画保护建议。
""",
    "carbonate_acid_erosion_record.md": """# 碳酸盐岩石酸蚀模拟实验记录表

一、实验目的：

探究酸性环境对碳酸盐岩石样品的影响，理解岩体风化和文物保护之间的关系。

二、实验原理：

碳酸钙可与酸反应生成二氧化碳、水和可溶性钙盐。

三、实验材料：

碳酸钙样品、稀醋酸、蒸馏水、滴管、烧杯、电子天平。

四、实验步骤：

1. 称取等质量碳酸钙样品。

2. 分别加入蒸馏水和稀醋酸。

3. 观察气泡、质量变化和表面形貌变化。

4. 记录实验数据。

五、数据记录表：

样品编号 | 处理液体 | 反应现象 | 质量变化 | 结论

六、误差分析：

七、文物保护启示：
""",
    "course_resource_checklist.md": """# 花山岩画化学课程资源建设清单

一、文化资源：

花山岩画实景图、世界遗产介绍、骆越文化资料。

二、化学资源：

赤铁矿与氧化铁、碳酸盐岩体风化、酸雨腐蚀、无机保护材料、高分子保护材料。

三、教学资源：

教学课件、学习单、实验记录表、评价量表、学生作品模板。

四、拓展资源：

视频链接、二维码资源、优秀作品展示、课程成果报告。
""",
}


RESOURCE_SEEDS = [
    {
        "title": "左江花山岩画文化景观世界遗产基础资料",
        "category": "阅读资料",
        "keywords": "花山岩画, 世界文化遗产, 骆越文化, 喀斯特地貌",
        "grade_level": "高中",
        "chapter": "地方文化与化学真实情境",
        "description": "UNESCO 世界遗产中心关于左江花山岩画文化景观的基础介绍，可用于课程导入、文化背景介绍和真实情境创设。",
        "resource_type": "external",
        "source_name": "UNESCO 世界遗产中心",
        "source_url": "https://whc.unesco.org/zh/list/1508",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画实景图文资料",
        "category": "花山岩画图片",
        "keywords": "花山岩画, 实景图, 崇左宁明, 赭红岩画",
        "grade_level": "高中",
        "chapter": "课程导入与情境创设",
        "description": "新华网关于花山岩画的图文报道，可作为课程资源中的实景图片来源和背景阅读材料。",
        "resource_type": "external",
        "source_name": "新华网",
        "source_url": "https://www.news.cn/photo/2023-08/09/c_1129794963.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画颜料成分与赤铁矿资料",
        "category": "阅读资料",
        "keywords": "赤铁矿, 三氧化二铁, Fe2O3, 矿物颜料, 氧化铁",
        "grade_level": "高中",
        "chapter": "铁及其化合物",
        "description": "用于支持“花山岩画红色颜料成分模拟探究”实验任务，可联系氧化铁、铁元素价态、矿物颜料稳定性等化学知识。",
        "resource_type": "external",
        "source_name": "新华网",
        "source_url": "https://www.news.cn/photo/2023-08/09/c_1129794963.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画历史背景与颜料资料",
        "category": "阅读资料",
        "keywords": "花山岩画, Fe2O3, 铁系矿物颜料, 骆越人",
        "grade_level": "高中",
        "chapter": "化学与传统文化",
        "description": "人民网文章中包含花山岩画作画时间、作者、颜料、数量和保护研究等信息，可作为课程阅读资料。",
        "resource_type": "external",
        "source_name": "人民网",
        "source_url": "https://paper.people.com.cn/rmzk/html/2019-03/11/content_1913150.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "普通高中化学课程标准官方资料",
        "category": "课程标准截图",
        "keywords": "普通高中化学课程标准, 核心素养, 真实情境, 传统文化",
        "grade_level": "高中",
        "chapter": "课程标准依据",
        "description": "教育部发布的普通高中课程方案和课程标准，可作为本系统课程资源建设、课程依据和教学目标设计的官方来源。",
        "resource_type": "external",
        "source_name": "教育部",
        "source_url": "https://www.moe.gov.cn/srcsite/A26/s8001/202006/t20200603_462199.html",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画保护材料与岩体修复资料",
        "category": "阅读资料",
        "keywords": "岩画保护, 水硬性石灰, 岩体裂隙, 文物保护材料",
        "grade_level": "高中",
        "chapter": "材料化学与文物保护",
        "description": "新华网关于花山岩画保护工作的报道，可用于设计“岩画风化因素探究”“保护材料选择”等教学任务。",
        "resource_type": "external",
        "source_name": "新华网",
        "source_url": "https://www.xinhuanet.com/politics/2016-07/15/c_1119228123.htm",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "CCTV 左江花山岩画专题资源",
        "category": "实验视频",
        "keywords": "花山岩画, 世界文化遗产, 视频资源, 课程导入",
        "grade_level": "高中",
        "chapter": "课程导入与拓展观看",
        "description": "CCTV 关于左江花山岩画的专题页面，可作为课程视频导入和二维码拓展资源。",
        "resource_type": "external",
        "source_name": "CCTV",
        "source_url": "https://tv.cctv.com/yskd/special/hsyh/m/index.shtml",
        "file_path": None,
        "is_recommended": True,
    },
    {
        "title": "花山岩画化学课程学习单模板",
        "category": "学习单",
        "keywords": "学习单, 氧化铁, 赤铁矿, 花山岩画, 化学探究",
        "grade_level": "高中",
        "chapter": "铁及其化合物",
        "description": "系统自动生成的本地学习单模板，用于学生记录花山岩画颜料成分、化学原理和实验探究问题。",
        "resource_type": "local",
        "source_name": "系统内置资源",
        "source_url": None,
        "file_path": "uploads/resources/huashan_chemistry_worksheet.md",
        "is_recommended": True,
    },
    {
        "title": "碳酸盐岩石酸蚀模拟实验记录表",
        "category": "学习单",
        "keywords": "碳酸钙, 酸蚀, 岩体风化, 化学平衡, 实验记录",
        "grade_level": "高中",
        "chapter": "化学反应原理与物质变化",
        "description": "系统自动生成的实验记录表，用于学生记录酸性条件下碳酸盐岩石模拟样品的变化现象和数据分析。",
        "resource_type": "local",
        "source_name": "系统内置资源",
        "source_url": None,
        "file_path": "uploads/resources/carbonate_acid_erosion_record.md",
        "is_recommended": True,
    },
    {
        "title": "花山岩画课程资源建设清单",
        "category": "教学课件",
        "keywords": "课程资源, 校本课程, 花山岩画, 化学教学",
        "grade_level": "高中",
        "chapter": "校本课程开发",
        "description": "系统自动生成的课程资源建设清单，便于教师整理课程图片、学习单、实验资料、视频二维码和成果材料。",
        "resource_type": "local",
        "source_name": "系统内置资源",
        "source_url": None,
        "file_path": "uploads/resources/course_resource_checklist.md",
        "is_recommended": True,
    },
]


def make_user(username, password, real_name, role, class_name="", email=""):
    user = User(
        username=username,
        real_name=real_name,
        role=role,
        class_name=class_name,
        email=email,
        status="active",
    )
    user.set_password(password)
    return user


def ensure_default_users():
    defaults = [
        ("admin", "admin123", "系统管理员", "admin", "", "admin@example.com"),
        ("teacher", "teacher123", "化学教师", "teacher", "高一年级", "teacher@example.com"),
        ("student", "student123", "示例学生", "student", "高一1班", "student@example.com"),
    ]
    for username, password, real_name, role, class_name, email in defaults:
        if not User.query.filter_by(username=username).first():
            db.session.add(make_user(username, password, real_name, role, class_name, email))
    db.session.commit()


def migrate_course_resource_table():
    rows = db.session.execute(db.text("PRAGMA table_info(course_resources)")).fetchall()
    existing = {row[1] for row in rows}
    for column_name, column_type in RESOURCE_COLUMNS.items():
        if column_name not in existing:
            db.session.execute(db.text(f"ALTER TABLE course_resources ADD COLUMN {column_name} {column_type}"))
    db.session.commit()


def create_resource_files():
    os.makedirs(Config.RESOURCE_UPLOAD_FOLDER, exist_ok=True)
    for filename, content in RESOURCE_FILES.items():
        path = os.path.join(Config.RESOURCE_UPLOAD_FOLDER, filename)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)


def seed_course_resources():
    teacher = User.query.filter_by(username="teacher").first() or User.query.filter_by(username="admin").first()
    for data in RESOURCE_SEEDS:
        existing = CourseResource.query.filter_by(title=data["title"]).first()
        if existing:
            for key in ["source_url", "source_name", "resource_type", "file_path"]:
                if not getattr(existing, key, None) and data.get(key):
                    setattr(existing, key, data[key])
            continue
        db.session.add(CourseResource(uploader_id=teacher.id if teacher else None, **data))
    db.session.commit()


def seed_settings():
    defaults = [
        ("school_name", "崇左花山岩画化学校本课程基地", "学校或课程基地名称"),
        ("course_theme", "花山岩画矿物颜料与岩体保护", "系统默认课程主题"),
        ("contact_email", "chemistry@example.com", "课程组联系邮箱"),
    ]
    for key, value, description in defaults:
        if not SystemSetting.query.filter_by(setting_key=key).first():
            db.session.add(SystemSetting(setting_key=key, setting_value=value, description=description, updated_at=datetime.utcnow()))
    db.session.commit()


def init_database(flask_app, verbose=True):
    with flask_app.app_context():
        os.makedirs(os.path.join(flask_app.root_path, "database"), exist_ok=True)
        os.makedirs(Config.RESOURCE_UPLOAD_FOLDER, exist_ok=True)
        db.create_all()
        migrate_course_resource_table()
        ensure_default_users()
        seed_settings()
        create_resource_files()
        seed_course_resources()
        if verbose:
            print("数据库兼容迁移完成。")
            print("课程资源种子数据已写入，已有同名资源不会重复插入。")
            print("本地资源文件目录：uploads/resources/")
            print("默认账号：admin/admin123，teacher/teacher123，student/student123")


if __name__ == "__main__":
    from app import app as flask_app

    print("初始化脚本执行完成。应用导入时已完成数据库兼容迁移和课程资源种子数据检查。")

"""数据库初始化：建表 + 种子数据（默认分类与管理员账号）。

运行：python -m app.init_db
"""
from .database import Base, SessionLocal, engine
from .models import CourseCategory, User
from .security import hash_password


def init() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for name, desc in (
            ("考研", "考研公共课与专业课"),
            ("四六级", "英语四六级备考"),
            ("其他", "其他技能课程"),
        ):
            if not db.query(CourseCategory).filter(CourseCategory.name == name).first():
                db.add(CourseCategory(name=name, description=desc))

        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(
                username="admin",
                hashed_password=hash_password("admin123"),
                real_name="系统管理员",
                role="admin",
            ))
        if not db.query(User).filter(User.username == "teacher").first():
            db.add(User(
                username="teacher",
                hashed_password=hash_password("teacher123"),
                real_name="示例讲师",
                role="teacher",
            ))
        db.commit()
        print("初始化完成：默认分类 3 条，管理员 admin/admin123，讲师 teacher/teacher123")
    finally:
        db.close()


if __name__ == "__main__":
    init()

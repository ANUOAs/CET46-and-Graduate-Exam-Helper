"""数据库模型（SQLAlchemy ORM）。

覆盖：用户权限、课程领域、学习计划、社区互动、通知中心、AI 会话 六大域。
所有表均含 created_at，便于迭代交付与问题追踪。
"""
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text,
)
from sqlalchemy.orm import relationship

from .database import Base


# ---------------------------------------------------------------- 用户与权限
class User(Base):
    """用户表：学生 student / 教师 teacher / 管理员 admin"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False, comment="登录用户名")
    email = Column(String(120), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=True)
    avatar = Column(String(255), nullable=True)
    role = Column(String(20), default="student", nullable=False, index=True)
    status = Column(Boolean, default=True, nullable=False, comment="是否启用")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    progresses = relationship("LearningProgress", back_populates="user", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
    plans = relationship("StudyPlan", back_populates="user", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="user", cascade="all, delete-orphan")
    questions = relationship("Question", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    ai_sessions = relationship("AISession", back_populates="user", cascade="all, delete-orphan")


# ---------------------------------------------------------------- 课程领域
class CourseCategory(Base):
    """课程分类：考研 / 四六级 / 其他，后台可维护"""
    __tablename__ = "course_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, comment="如：考研、四六级")
    description = Column(String(255), nullable=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    courses = relationship("Course", back_populates="category")


class Course(Base):
    """课程主表：含排序字段与评分冗余字段，避免每次COUNT"""
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False, index=True, comment="课程名称")
    teacher_name = Column(String(50), index=True, comment="讲师名称")
    category_id = Column(Integer, ForeignKey("course_categories.id"), index=True)
    cover = Column(String(255), nullable=True, comment="封面图URL")
    description = Column(Text, nullable=True, comment="课程简介")
    outline = Column(Text, nullable=True, comment="课程目录（JSON或文本）")
    free_type = Column(String(20), default="free", comment="free/paid")
    status = Column(String(20), default="online", index=True, comment="online/offline 上下架")
    student_count = Column(Integer, default=0, comment="学习人数冗余计数")
    rating_sum = Column(Integer, default=0, comment="评分总分冗余")
    rating_count = Column(Integer, default=0, comment="评分人数冗余")
    created_at = Column(DateTime, default=datetime.utcnow, index=True, comment="最新上架依据")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = relationship("CourseCategory", back_populates="courses")
    materials = relationship("CourseMaterial", back_populates="course", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="course", cascade="all, delete-orphan")
    progresses = relationship("LearningProgress", back_populates="course", cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="course", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="course", cascade="all, delete-orphan")
    questions = relationship("Question", back_populates="course", cascade="all, delete-orphan")

    @property
    def avg_rating(self) -> float:
        return round(self.rating_sum / self.rating_count, 2) if self.rating_count else 0.0


class CourseMaterial(Base):
    """课程资源：视频或学习资料（PDF/文档）"""
    __tablename__ = "course_materials"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    file_type = Column(String(20), default="video", comment="video/pdf/doc")
    file_url = Column(String(500), nullable=False)
    duration = Column(Integer, default=0, comment="视频时长(秒)")
    sort_order = Column(Integer, default=0)
    uploader_id = Column(Integer, nullable=True, comment="上传人用户ID")
    uploader_name = Column(String(50), nullable=True, comment="上传人用户名")
    created_at = Column(DateTime, default=datetime.utcnow)

    course = relationship("Course", back_populates="materials")


class Favorite(Base):
    """收藏表"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="favorites")
    course = relationship("Course", back_populates="favorites")


class LearningProgress(Base):
    """学习进度：按资源粒度记录，可推断课程完成度"""
    __tablename__ = "learning_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    material_id = Column(Integer, ForeignKey("course_materials.id"), nullable=True)
    progress = Column(Float, default=0.0, comment="0-100")
    last_position = Column(Integer, default=0, comment="视频上次播放秒数")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="progresses")
    course = relationship("Course", back_populates="progresses")


class Rating(Base):
    """课程评分：一个用户对一门课仅一条"""
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    score = Column(Integer, nullable=False, comment="1-5")
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="ratings")
    course = relationship("Course", back_populates="ratings")


# ---------------------------------------------------------------- 学习计划
class StudyPlan(Base):
    """学习计划：手动创建 manual / AI 生成 ai，统一模型便于互相编辑"""
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    source = Column(String(20), default="manual", comment="manual/ai")
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True, index=True, comment="到期提醒依据")
    status = Column(String(20), default="active", comment="active/completed/archived")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="plans")
    tasks = relationship("PlanTask", back_populates="plan", cascade="all, delete-orphan")


class PlanTask(Base):
    """计划中的任务项：含到期时间与资源定位（AI提醒"在哪找资源"）"""
    __tablename__ = "plan_tasks"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    resource_url = Column(String(500), nullable=True, comment="关联资源地址")
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    due_date = Column(DateTime, nullable=True, index=True)
    status = Column(String(20), default="pending", comment="pending/done/overdue")
    created_at = Column(DateTime, default=datetime.utcnow)

    plan = relationship("StudyPlan", back_populates="tasks")


# ---------------------------------------------------------------- 学习社区
class Comment(Base):
    """课程评论：parent_id 自关联支持嵌套回复"""
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True, index=True, comment="父评论，NULL为顶层")
    content = Column(Text, nullable=False)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="comments")
    course = relationship("Course", back_populates="comments")
    # 自关联：一条评论可有多条回复；parent 为多对一，需指定 remote_side
    parent = relationship("Comment", remote_side=[id], back_populates="replies")
    replies = relationship("Comment", back_populates="parent", cascade="all, delete-orphan")


class Question(Base):
    """问答区：用户提问"""
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True, index=True)
    title = Column(String(150), nullable=False)
    content = Column(Text, nullable=False)
    is_solved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="questions")
    course = relationship("Course", back_populates="questions")
    answers = relationship("Answer", back_populates="question", cascade="all, delete-orphan")


class Answer(Base):
    """问答区回答：每位用户均可回复"""
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_accepted = Column(Boolean, default=False, comment="是否被采纳")
    created_at = Column(DateTime, default=datetime.utcnow)

    question = relationship("Question", back_populates="answers")
    user = relationship("User")


# ---------------------------------------------------------------- 通知中心
class Notification(Base):
    """站内通知：任务提醒/计划到期/课程更新"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    type = Column(String(30), index=True, comment="task_due/plan_due/course_update")
    title = Column(String(150), nullable=False)
    content = Column(Text, nullable=True)
    related_id = Column(Integer, nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="notifications")


# ---------------------------------------------------------------- AI 支撑
class AISession(Base):
    """AI 对话会话：多轮对话上下文容器"""
    __tablename__ = "ai_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(150), default="新对话")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="ai_sessions")
    messages = relationship("AIMessage", back_populates="session", cascade="all, delete-orphan")


class AIMessage(Base):
    """AI 对话消息：role=user/assistant"""
    __tablename__ = "ai_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("ai_sessions.id"), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("AISession", back_populates="messages")

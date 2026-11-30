"""Pydantic 模型：请求校验与响应序列化。"""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, Field


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Msg(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[object] = None


# ---------------------------------------------------------------- 用户与权限
class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=5, max_length=72)
    email: Optional[str] = None
    real_name: Optional[str] = None
    role: str = Field("student", pattern="^(student|teacher|admin)$")


class UserLogin(BaseModel):
    username: str
    password: str


class UserUpdate(BaseModel):
    email: Optional[str] = None
    real_name: Optional[str] = None
    avatar: Optional[str] = None


class PasswordReset(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=5, max_length=72)


class UserOut(ORMBase):
    id: int
    username: str
    email: Optional[str]
    real_name: Optional[str]
    avatar: Optional[str]
    role: str
    status: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------------------------------------------------------------- 课程领域
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    sort_order: int = 0


class CategoryOut(ORMBase):
    id: int
    name: str
    description: Optional[str]
    sort_order: int


class MaterialCreate(BaseModel):
    title: str
    file_type: str = "video"
    file_url: str
    duration: int = 0
    sort_order: int = 0


class MaterialOut(ORMBase):
    id: int
    course_id: int
    title: str
    file_type: str
    file_url: str
    duration: int
    sort_order: int
    uploader_id: Optional[int] = None
    uploader_name: Optional[str] = None


class CourseCreate(BaseModel):
    title: str
    teacher_name: Optional[str] = None
    category_id: Optional[int] = None
    cover: Optional[str] = None
    description: Optional[str] = None
    outline: Optional[str] = None
    free_type: str = "free"
    status: str = "online"


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    teacher_name: Optional[str] = None
    category_id: Optional[int] = None
    cover: Optional[str] = None
    description: Optional[str] = None
    outline: Optional[str] = None
    free_type: Optional[str] = None
    status: Optional[str] = None


class CourseOut(ORMBase):
    id: int
    title: str
    teacher_name: Optional[str]
    category_id: Optional[int]
    cover: Optional[str]
    description: Optional[str]
    outline: Optional[str]
    free_type: str
    status: str
    student_count: int
    avg_rating: float
    created_at: datetime

    category: Optional[CategoryOut] = None
    materials: Optional[List[MaterialOut]] = None


class RatingCreate(BaseModel):
    score: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class RatingOut(ORMBase):
    id: int
    user_id: int
    course_id: int
    score: int
    comment: Optional[str]
    created_at: datetime


class ProgressUpdate(BaseModel):
    material_id: Optional[int] = None
    progress: float = Field(0.0, ge=0, le=100)
    last_position: int = 0


class ProgressOut(ORMBase):
    id: int
    course_id: int
    material_id: Optional[int]
    progress: float
    last_position: int
    updated_at: datetime


# ---------------------------------------------------------------- 学习计划
class PlanCreate(BaseModel):
    title: str
    source: str = Field("manual", pattern="^(manual|ai)$")
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class PlanUpdate(BaseModel):
    title: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[str] = None


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    resource_url: Optional[str] = None
    course_id: Optional[int] = None
    due_date: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    resource_url: Optional[str] = None
    due_date: Optional[datetime] = None
    status: Optional[str] = None


class TaskOut(ORMBase):
    id: int
    plan_id: int
    title: str
    description: Optional[str]
    resource_url: Optional[str]
    course_id: Optional[int]
    due_date: Optional[datetime]
    status: str
    created_at: datetime


class PlanOut(ORMBase):
    id: int
    user_id: int
    title: str
    source: str
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    status: str
    created_at: datetime
    tasks: List[TaskOut] = []


# ---------------------------------------------------------------- 学习社区
class CommentCreate(BaseModel):
    course_id: int
    parent_id: Optional[int] = None
    content: str


class CommentOut(ORMBase):
    id: int
    user_id: int
    course_id: int
    parent_id: Optional[int]
    content: str
    like_count: int
    created_at: datetime
    replies: List["CommentOut"] = []


class QuestionCreate(BaseModel):
    course_id: Optional[int] = None
    title: str
    content: str


class QuestionOut(ORMBase):
    id: int
    user_id: int
    course_id: Optional[int]
    title: str
    content: str
    is_solved: bool
    created_at: datetime


class AnswerCreate(BaseModel):
    content: str


class AnswerOut(ORMBase):
    id: int
    question_id: int
    user_id: int
    content: str
    is_accepted: bool
    created_at: datetime


# ---------------------------------------------------------------- 通知中心
class NotificationOut(ORMBase):
    id: int
    user_id: int
    type: str
    title: str
    content: Optional[str]
    related_id: Optional[int]
    is_read: bool
    created_at: datetime


# ---------------------------------------------------------------- AI 支撑
class AISessionCreate(BaseModel):
    title: str = "新对话"


class AIMessageCreate(BaseModel):
    content: str


class AIMessageOut(ORMBase):
    id: int
    session_id: int
    role: str
    content: str
    created_at: datetime


class AISessionOut(ORMBase):
    id: int
    user_id: int
    title: str
    created_at: datetime
    messages: List[AIMessageOut] = []


class ReportQuery(BaseModel):
    period: str = Field("week", pattern="^(week|month)$")


CommentOut.model_rebuild()
AISessionOut.model_rebuild()

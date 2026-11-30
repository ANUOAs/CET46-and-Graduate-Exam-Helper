"""课程领域：分类、课程、资源、收藏、进度、评分。"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user, get_current_user_optional, get_current_admin, get_current_teacher
from ..utils import ok, Pagination

router = APIRouter(prefix="/courses", tags=["课程领域"])


# ---------------------------------------------------------------- 分类
@router.get("/categories", summary="课程分类列表")
def list_categories(db: Session = Depends(get_db)):
    items = db.query(models.CourseCategory).order_by(models.CourseCategory.sort_order).all()
    return ok([schemas.CategoryOut.model_validate(i).model_dump() for i in items])


@router.post("/categories", summary="[管理员] 新建课程分类")
def create_category(
    data: schemas.CategoryCreate,
    _: models.User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if db.query(models.CourseCategory).filter(models.CourseCategory.name == data.name).first():
        raise HTTPException(400, "分类已存在")
    item = models.CourseCategory(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok(schemas.CategoryOut.model_validate(item).model_dump(), "分类已创建")


# ---------------------------------------------------------------- 课程查询
@router.get("", summary="课程列表（多维筛选/排序/模糊搜索）")
def list_courses(
    category_id: Optional[int] = None,
    free_type: Optional[str] = None,
    keyword: Optional[str] = None,
    sort_by: str = "latest",  # latest / students / rating
    page: Pagination = Depends(),
    db: Session = Depends(get_db),
    current: Optional[models.User] = Depends(get_current_user_optional),
):
    # 管理员可看到全部课程（含已下架），其他用户只看上架课程
    q = db.query(models.Course)
    if not current or current.role != "admin":
        q = q.filter(models.Course.status == "online")
    if category_id:
        q = q.filter(models.Course.category_id == category_id)
    if free_type:
        q = q.filter(models.Course.free_type == free_type)
    if keyword:
        kw = f"%{keyword}%"
        q = q.filter(or_(
            models.Course.title.like(kw),
            models.Course.teacher_name.like(kw),
        ))

    if sort_by == "students":
        q = q.order_by(models.Course.student_count.desc())
    elif sort_by == "rating":
        q = q.order_by(
            (models.Course.rating_sum * 1.0 / func.nullif(models.Course.rating_count, 0)).desc()
        )
    else:
        q = q.order_by(models.Course.created_at.desc())

    total = q.count()
    items = q.offset(page.offset).limit(page.page_size).all()
    return ok({
        "total": total,
        "page": page.page,
        "page_size": page.page_size,
        "items": [schemas.CourseOut.model_validate(i).model_dump() for i in items],
    })


@router.get("/{course_id}", summary="课程详情")
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(404, "课程不存在")
    data = schemas.CourseOut.model_validate(course).model_dump()
    data["materials"] = [
        schemas.MaterialOut.model_validate(m).model_dump() for m in course.materials
    ]
    return ok(data)


# ---------------------------------------------------------------- 课程管理（管理员/教师）
@router.post("", summary="[管理员/教师] 新建课程")
def create_course(
    data: schemas.CourseCreate,
    _: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    item = models.Course(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok(schemas.CourseOut.model_validate(item).model_dump(), "课程已创建")


@router.put("/{course_id}", summary="[管理员/教师] 编辑课程/上下架")
def update_course(
    course_id: int,
    data: schemas.CourseUpdate,
    _: models.User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(404, "课程不存在")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(course, field, value)
    db.commit()
    db.refresh(course)
    return ok(schemas.CourseOut.model_validate(course).model_dump(), "课程已更新")


# ---------------------------------------------------------------- 课程资源
@router.post("/{course_id}/materials", summary="[所有登录用户] 添加视频/资料")
def add_material(
    course_id: int,
    data: schemas.MaterialCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.query(models.Course).filter(models.Course.id == course_id).first():
        raise HTTPException(404, "课程不存在")
    item = models.CourseMaterial(
        course_id=course_id,
        uploader_id=current.id,
        uploader_name=current.real_name or current.username,
        **data.model_dump(),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok(schemas.MaterialOut.model_validate(item).model_dump(), "资源已添加")


@router.delete("/{course_id}/materials/{material_id}", summary="[本人或管理员] 删除资料")
def delete_material(
    course_id: int,
    material_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(models.CourseMaterial).filter(
        models.CourseMaterial.id == material_id,
        models.CourseMaterial.course_id == course_id,
    ).first()
    if not item:
        raise HTTPException(404, "资料不存在")
    # 上传人本人可删自己的；管理员可管理（删除）任何人上传的资料
    is_owner = item.uploader_id == current.id
    is_admin = current.role == "admin"
    if not (is_owner or is_admin):
        raise HTTPException(403, "只能删除自己上传的资料，或由管理员删除")
    db.delete(item)
    db.commit()
    return ok({"id": material_id}, "资料已删除")


# ---------------------------------------------------------------- 收藏
@router.post("/{course_id}/favorite", summary="收藏/取消收藏（切换）")
def toggle_favorite(
    course_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.query(models.Course).filter(models.Course.id == course_id).first():
        raise HTTPException(404, "课程不存在")
    fav = db.query(models.Favorite).filter(
        models.Favorite.user_id == current.id,
        models.Favorite.course_id == course_id,
    ).first()
    if fav:
        db.delete(fav)
        db.commit()
        return ok({"favorited": False}, "已取消收藏")
    db.add(models.Favorite(user_id=current.id, course_id=course_id))
    db.commit()
    return ok({"favorited": True}, "已收藏")


@router.get("/favorites/me", summary="我的收藏")
def my_favorites(
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = db.query(models.Course).join(models.Favorite).filter(
        models.Favorite.user_id == current.id
    ).all()
    return ok([schemas.CourseOut.model_validate(i).model_dump() for i in items])


# ---------------------------------------------------------------- 学习进度
@router.put("/{course_id}/progress", summary="上报学习进度")
def update_progress(
    course_id: int,
    data: schemas.ProgressUpdate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prog = db.query(models.LearningProgress).filter(
        models.LearningProgress.user_id == current.id,
        models.LearningProgress.course_id == course_id,
    ).first()
    if not prog:
        prog = models.LearningProgress(user_id=current.id, course_id=course_id)
        db.add(prog)
        # 首次学习，课程学习人数 +1
        course = db.query(models.Course).filter(models.Course.id == course_id).first()
        if course:
            course.student_count += 1
    prog.material_id = data.material_id
    prog.progress = data.progress
    prog.last_position = data.last_position
    db.commit()
    db.refresh(prog)
    return ok(schemas.ProgressOut.model_validate(prog).model_dump(), "进度已更新")


@router.get("/progress/me", summary="我的学习进度")
def my_progress(
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = db.query(models.LearningProgress).filter(
        models.LearningProgress.user_id == current.id
    ).all()
    return ok([schemas.ProgressOut.model_validate(i).model_dump() for i in items])


# ---------------------------------------------------------------- 评分
@router.post("/{course_id}/rate", summary="课程评分（1-5）")
def rate_course(
    course_id: int,
    data: schemas.RatingCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(404, "课程不存在")
    rating = db.query(models.Rating).filter(
        models.Rating.user_id == current.id,
        models.Rating.course_id == course_id,
    ).first()
    if rating:
        old = rating.score
        rating.score = data.score
        rating.comment = data.comment
        course.rating_sum += data.score - old
    else:
        db.add(models.Rating(
            user_id=current.id, course_id=course_id,
            score=data.score, comment=data.comment,
        ))
        course.rating_sum += data.score
        course.rating_count += 1
    db.commit()
    return ok(message="评分成功")

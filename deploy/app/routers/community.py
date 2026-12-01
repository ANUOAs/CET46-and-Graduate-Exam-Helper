"""学习社区：课程评论（嵌套回复）、问答区。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user, get_current_admin
from ..utils import ok

router = APIRouter(prefix="/community", tags=["学习社区"])


def _build_comment_tree(comments):
    """将扁平评论列表组装成树（仅两层展开，回复挂到父节点下）。"""
    by_id = {c.id: schemas.CommentOut.model_validate(c).model_dump() for c in comments}
    roots = []
    for c in comments:
        node = by_id[c.id]
        node["replies"] = []
        if c.parent_id and c.parent_id in by_id:
            by_id[c.parent_id]["replies"].append(node)
        else:
            roots.append(node)
    return roots


# ---------------------------------------------------------------- 课程评论
@router.get("/comments/{course_id}", summary="课程评论列表（含回复）")
def list_comments(course_id: int, db: Session = Depends(get_db)):
    items = db.query(models.Comment).filter(
        models.Comment.course_id == course_id
    ).order_by(models.Comment.created_at.asc()).all()
    return ok(_build_comment_tree(items))


@router.post("/comments", summary="发表评论或回复")
def create_comment(
    data: schemas.CommentCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if data.parent_id:
        parent = db.query(models.Comment).filter(models.Comment.id == data.parent_id).first()
        if not parent:
            raise HTTPException(404, "父评论不存在")
        if parent.parent_id:
            raise HTTPException(400, "仅支持两层回复")
    if not db.query(models.Course).filter(models.Course.id == data.course_id).first():
        raise HTTPException(404, "课程不存在")
    item = models.Comment(user_id=current.id, **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok({"id": item.id}, "评论成功")


@router.post("/comments/{comment_id}/like", summary="评论点赞")
def like_comment(comment_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not item:
        raise HTTPException(404, "评论不存在")
    item.like_count += 1
    db.commit()
    return ok({"like_count": item.like_count})


@router.delete("/comments/{comment_id}", summary="[作者/管理员] 删除评论或回复")
def delete_comment(
    comment_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not item:
        raise HTTPException(404, "评论不存在")
    is_owner = item.user_id == current.id
    is_admin = current.role == "admin"
    if not (is_owner or is_admin):
        raise HTTPException(403, "只有评论作者或管理员可以删除")
    # 删除顶层评论时，级联删除其下所有回复；删除回复只删自己
    ids = [item.id]
    if item.parent_id is None:
        child_ids = [
            c.id for c in db.query(models.Comment).filter(
                models.Comment.parent_id == item.id
            ).all()
        ]
        ids.extend(child_ids)
    db.query(models.Comment).filter(models.Comment.id.in_(ids)).delete(
        synchronize_session=False
    )
    db.commit()
    return ok({"deleted": ids}, "评论已删除")


# ---------------------------------------------------------------- 问答区
@router.get("/questions", summary="问答列表")
def list_questions(course_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(models.Question)
    if course_id:
        q = q.filter(models.Question.course_id == course_id)
    items = q.order_by(models.Question.created_at.desc()).all()
    return ok([schemas.QuestionOut.model_validate(i).model_dump() for i in items])


@router.post("/questions", summary="提问")
def create_question(
    data: schemas.QuestionCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = models.Question(user_id=current.id, **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok(schemas.QuestionOut.model_validate(item).model_dump(), "提问成功")


@router.get("/questions/{question_id}", summary="问题详情（含回答）")
def get_question(question_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not item:
        raise HTTPException(404, "问题不存在")
    data = schemas.QuestionOut.model_validate(item).model_dump()
    answers = db.query(models.Answer).filter(
        models.Answer.question_id == question_id
    ).order_by(models.Answer.is_accepted.desc(), models.Answer.created_at).all()
    data["answers"] = [schemas.AnswerOut.model_validate(a).model_dump() for a in answers]
    return ok(data)


@router.delete("/questions/{question_id}", summary="[提问者/管理员] 删除问题")
def delete_question(
    question_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.query(models.Question).filter(models.Question.id == question_id).first()
    if not item:
        raise HTTPException(404, "问题不存在")
    is_owner = item.user_id == current.id
    is_admin = current.role == "admin"
    if not (is_owner or is_admin):
        raise HTTPException(403, "只有提问者或管理员可以删除")
    db.query(models.Answer).filter(models.Answer.question_id == question_id).delete(
        synchronize_session=False
    )
    db.delete(item)
    db.commit()
    return ok({"deleted": question_id}, "问题已删除")


@router.post("/questions/{question_id}/answers", summary="回答问题")
def create_answer(
    question_id: int,
    data: schemas.AnswerCreate,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.query(models.Question).filter(models.Question.id == question_id).first():
        raise HTTPException(404, "问题不存在")
    item = models.Answer(
        question_id=question_id, user_id=current.id, content=data.content
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok(schemas.AnswerOut.model_validate(item).model_dump(), "回答成功")


@router.post("/answers/{answer_id}/accept", summary="[提问者] 采纳答案")
def accept_answer(
    answer_id: int,
    current: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    answer = db.query(models.Answer).join(models.Question).filter(
        models.Answer.id == answer_id,
        models.Question.user_id == current.id,
    ).first()
    if not answer:
        raise HTTPException(404, "答案不存在或非提问者无权操作")
    db.query(models.Answer).filter(
        models.Answer.question_id == answer.question_id
    ).update({"is_accepted": False})
    answer.is_accepted = True
    answer.question.is_solved = True
    db.commit()
    return ok(message="已采纳")

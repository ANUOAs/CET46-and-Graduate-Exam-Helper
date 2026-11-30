"""文件上传：视频/学习资料（教师/管理员）。"""
from fastapi import APIRouter, Depends, File, UploadFile

from .. import models
from ..deps import get_current_teacher
from ..services.storage import save_upload
from ..utils import ok

router = APIRouter(prefix="/upload", tags=["文件存储"])


@router.post("", summary="[管理员/教师] 上传视频/资料")
def upload_file(
    file: UploadFile = File(...),
    subdir: str = "materials",
    _: models.User = Depends(get_current_teacher),
):
    url = save_upload(file, subdir)
    return ok({"url": url, "filename": file.filename}, "上传成功")

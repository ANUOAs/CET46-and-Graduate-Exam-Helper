"""文件存储：本地文件系统（开发友好），预留对象存储替换点。

生产可替换为 OSS/MinIO：只需把 save_upload 改为上传并返回 URL 即可，
调用方（课程资源接口）无需改动。
"""
import os
import shutil
import uuid

from fastapi import UploadFile

from ..config import settings


def save_upload(file: UploadFile, subdir: str = "materials") -> str:
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else "bin"
    name = f"{uuid.uuid4().hex}.{ext}"
    dir_path = os.path.join(settings.UPLOAD_DIR, subdir)
    os.makedirs(dir_path, exist_ok=True)
    path = os.path.join(dir_path, name)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return f"/uploads/{subdir}/{name}"

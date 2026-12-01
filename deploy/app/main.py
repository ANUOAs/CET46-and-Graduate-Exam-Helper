"""FastAPI 应用入口。"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401 确保模型注册到 Base.metadata
from .config import settings
from .database import Base, engine
from .routers import auth, course, plan, community, notification, ai, admin, upload
from .services.scheduler import start_scheduler
from .utils import ok


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时自动建表（课程项目够用；生产建议换 Alembic 迁移）
    Base.metadata.create_all(bind=engine)
    _ensure_material_uploader_columns()  # 旧库补列：资料上传人
    start_scheduler()  # 每天 08:00 生成到期提醒
    yield


def _ensure_material_uploader_columns():
    """为旧版本数据库补上资料上传人字段（SQLite 轻量迁移）。"""
    from sqlalchemy import inspect, text
    try:
        cols = {c["name"] for c in inspect(engine).get_columns("course_materials")}
        with engine.begin() as conn:
            if "uploader_id" not in cols:
                conn.execute(text("ALTER TABLE course_materials ADD COLUMN uploader_id INTEGER"))
            if "uploader_name" not in cols:
                conn.execute(text("ALTER TABLE course_materials ADD COLUMN uploader_name VARCHAR(50)"))
    except Exception:
        pass


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="基于 Python 的学习平台后端，符合 RESTful 风格，自动生成 Swagger 文档。",
    lifespan=lifespan,
)

# 前后端分离：开发阶段放开跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态资源（上传的视频/资料）
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR, check_dir=False), name="uploads")

# 注册所有路由
for router in (
    auth.router, course.router, plan.router, community.router,
    notification.router, ai.router, admin.router, upload.router,
):
    app.include_router(router, prefix=settings.API_V1_PREFIX)


# ---- 单端口部署：由 FastAPI 同时托管前端页面与 API ----
import os
from fastapi.responses import FileResponse

WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web")


@app.get("/healthz", include_in_schema=False)
def healthz():
    data = {"status": "ok", "docs": "/docs", "api_prefix": settings.API_V1_PREFIX}
    # 合并本机 AI 服务健康状态：内联 AI 界面通过同源 /healthz 判断 AI 是否在线，
    # 需要 ai_tables / model / available_models 等字段。
    try:
        import json as _json
        import urllib.request as _ur
        _ai_url = os.getenv("AI_API_BASE", "http://127.0.0.1:8020").rstrip("/") + "/healthz"
        with _ur.urlopen(_ai_url, timeout=3) as _r:
            _ai = _json.loads(_r.read().decode("utf-8")).get("data", {})
        for _k in ("tables", "ai_tables", "prompt_version", "model",
                   "available_models", "db", "identity_source", "data_from_real_db"):
            if _k in _ai:
                data[_k] = _ai[_k]
    except Exception:
        pass
    return ok(data)


# ---- AI 服务反向代理：让局域网用户只访问 8000，由后端转发到本机 8020 ----
# 页面里的 AI 内联脚本默认请求 HTTP 同域的 /ai/*，这里统一转发，
# 避免组员浏览器直连 8020（8020 常被防火墙拦截或只绑本机）。
import urllib.request as _urlreq
import urllib.error as _urlerr
from fastapi import Request  # noqa: E402
from fastapi.responses import Response, JSONResponse  # noqa: E402
from starlette.concurrency import run_in_threadpool  # noqa: E402

_AI_LOCAL = os.getenv("AI_API_BASE", "http://127.0.0.1:8020").rstrip("/")


def _do_ai_proxy(target, body, headers, method):
    req = _urlreq.Request(target, data=body if body else None, headers=headers,
                          method=method)
    try:
        with _urlreq.urlopen(req, timeout=180) as resp:
            payload = resp.read()
            ctype = resp.headers.get("Content-Type", "application/json")
            return Response(content=payload, status_code=resp.status,
                            media_type=ctype.split(";")[0])
    except _urlerr.HTTPError as e:
        return Response(content=e.read(), status_code=e.code,
                        media_type="application/json")
    except Exception as e:
        return JSONResponse(status_code=502,
                            content={"code": 1, "message": "AI proxy error: %s" % e})


@app.api_route("/ai/{ai_path:path}", methods=["GET", "POST", "OPTIONS"], include_in_schema=False)
async def ai_proxy(ai_path: str, request: Request):
    target = _AI_LOCAL + "/ai/" + ai_path
    if request.url.query:
        target += "?" + request.url.query
    body = await request.body()
    headers = {}
    for h in ("content-type", "authorization", "x-user-id"):
        v = request.headers.get(h)
        if v:
            headers[h] = v
    return await run_in_threadpool(_do_ai_proxy, target, body, headers, request.method)


# ---- 临时诊断日志：记录注册/登录请求，定位组员注册失败 ----
import logging as _logging
_diag = _logging.getLogger("reg_diag")
_diag.setLevel(_logging.INFO)


@app.middleware("http")
async def diag_auth(request: Request, call_next):
    if "/auth/" in request.url.path:
        try:
            _body = await request.body()
        except Exception:
            _body = b""
        _diag.warning("AUTH_REQ %s %s from=%s body=%s",
                      request.method, request.url.path,
                      request.client.host if request.client else "?",
                      _body.decode("utf-8", "ignore")[:200])
    resp = await call_next(request)
    if "/auth/" in request.url.path:
        _diag.warning("AUTH_RES %s status=%s", request.url.path, resp.status_code)
    return resp


# 前端静态子目录（Vite 产物：assets、courseware 等）
if os.path.isdir(WEB_DIR):
    for sub in ("assets", "courseware"):
        p = os.path.join(WEB_DIR, sub)
        if os.path.isdir(p):
            app.mount(f"/{sub}", StaticFiles(directory=p), name=sub)

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        # hash 路由下所有页面都指向同一个 index.html
        candidate = os.path.join(WEB_DIR, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(os.path.join(WEB_DIR, "index.html"))
else:
    @app.get("/", include_in_schema=False)
    def root():
        return ok({
            "name": settings.PROJECT_NAME,
            "docs": "/docs",
            "api_prefix": settings.API_V1_PREFIX,
        })

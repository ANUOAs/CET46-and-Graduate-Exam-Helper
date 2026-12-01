"""全局配置：所有可变量均可通过 .env 或环境变量覆盖。"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "学习平台后端 API"
    API_V1_PREFIX: str = "/api/v1"

    # 使用内置 SQLite 数据库
    # DATABASE_URL=sqlite:///./learning_platform.db
    DATABASE_URL: str = "sqlite:///./learning_platform.db"

    SECRET_KEY: str = "dev-secret-key-change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 天

    UPLOAD_DIR: str = "uploads"

    # AI 服务对接点（由 AI 模块工程师实现，后端只负责调用与会话管理）
    AI_API_BASE_URL: str = ""
    AI_API_KEY: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

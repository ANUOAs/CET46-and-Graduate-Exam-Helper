"""通用工具：统一响应格式与分页参数。"""
from typing import Any

from fastapi import Query


def ok(data: Any = None, message: str = "success") -> dict:
    return {"code": 0, "message": message, "data": data}


def fail(message: str = "error", code: int = 1, data: Any = None) -> dict:
    return {"code": code, "message": message, "data": data}


class Pagination:
    def __init__(self, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100)):
        self.page = page
        self.page_size = page_size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

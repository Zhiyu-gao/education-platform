"""Authentication and authorization for the AI service.

The AI service does not issue tokens. It forwards the caller token to the RuoYi
backend so logout, expiration and role changes take effect in one place.
"""
import asyncio
import os

import requests
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

BACKEND_URL = os.getenv("EDU_BACKEND_INTERNAL_URL", "http://edu-backend:8080").rstrip("/")
PUBLIC_PREFIXES = ("/llm-status", "/files/")


def _load_login_user(token: str):
    try:
        response = requests.get(
            f"{BACKEND_URL}/getInfo",
            headers={"Authorization": f"Bearer {token}"},
            timeout=(2, 6),
        )
        body = response.json()
    except (requests.RequestException, ValueError):
        return None
    if response.status_code != 200 or body.get("code") != 200 or not body.get("user"):
        return None
    return body


def _is_admin(login_user: dict) -> bool:
    roles = {str(role).lower() for role in (login_user.get("roles") or [])}
    permissions = set(login_user.get("permissions") or [])
    return "admin" in roles or "*:*:*" in permissions


def _requires_admin(request: Request) -> bool:
    path = request.url.path
    if path in {"/rag-api/rebuild-index", "/train-prediction-model"}:
        return True
    return request.method == "DELETE" and (
        path.startswith("/datasets/") or path.startswith("/rag-api/datasets/")
    )


class AIAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if request.method == "OPTIONS" or any(path.startswith(prefix) for prefix in PUBLIC_PREFIXES):
            return await call_next(request)

        authorization = request.headers.get("Authorization", "")
        token = authorization.removeprefix("Bearer ").strip()
        if not token:
            return JSONResponse({"code": 401, "msg": "请先登录后再使用 AI 功能"}, status_code=401)

        login_user = await asyncio.to_thread(_load_login_user, token)
        if login_user is None:
            return JSONResponse({"code": 401, "msg": "登录状态无效或已过期"}, status_code=401)
        if _requires_admin(request) and not _is_admin(login_user):
            return JSONResponse({"code": 403, "msg": "该 AI 管理操作仅限管理员"}, status_code=403)

        request.state.login_user = login_user
        return await call_next(request)

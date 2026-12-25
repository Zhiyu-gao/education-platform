import json
import os
import subprocess
import time
import uuid

import pytest
import requests

BASE = os.environ.get("EDU_BASE_URL", "http://127.0.0.1:81").rstrip("/")
API = BASE + "/prod-api"
AI = BASE + "/ai-api"
REDIS_CONTAINER = os.environ.get("EDU_REDIS_CONTAINER", "edu_redis")
DB_CONTAINER = os.environ.get("EDU_DB_CONTAINER", "edu_mysql")
DB_NAME = os.environ.get("EDU_DB_NAME", "ry-vue")

ADMIN_USER = os.environ.get("EDU_ADMIN_USER", "zhiyu")
ADMIN_PASS = os.environ.get("EDU_ADMIN_PASS", "Aa451145473")
GRADE_NO = 1
CLASS_NO = 1
TEST_PASS = "CiTest12345!"


def wait_http(url: str, timeout: int = 45) -> None:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            r = requests.get(url, timeout=3)
            if r.status_code < 500:
                return
            last = f"HTTP {r.status_code}"
        except Exception as exc:  # pragma: no cover - diagnostics
            last = repr(exc)
        time.sleep(1)
    raise RuntimeError(f"service not ready: {url} ({last})")


def headers(token=None):
    h = {}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def call(method: str, path: str, token=None, timeout: int = 20, **kwargs):
    r = requests.request(method, f"{API}{path}", headers=headers(token), timeout=timeout, **kwargs)
    try:
        body = r.json()
    except Exception:
        body = {"_raw": r.text[:300]}
    return r, body


def is_ok(resp) -> bool:
    r, body = resp
    return r.status_code == 200 and isinstance(body, dict) and body.get("code") == 200


def is_denied(resp) -> bool:
    r, body = resp
    if r.status_code in (401, 403):
        return True
    return isinstance(body, dict) and body.get("code") in (401, 403)


def mysql_exec(sql: str) -> None:
    if os.environ.get("CI_SKIP_DB_CLEANUP") == "1":
        return
    try:
        subprocess.run(
            [
                "docker",
                "exec",
                "-i",
                DB_CONTAINER,
                "mysql",
                "-uroot",
                "-p123456",
                "-N",
                DB_NAME,
            ],
            input=sql,
            text=True,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except Exception:
        pass


def ruoyi_login(username: str, password: str) -> str:
    cap = requests.get(f"{API}/captchaImage", timeout=10)
    assert cap.status_code == 200, cap.text[:200]
    cj = cap.json()
    assert cj.get("code") == 200, f"captcha endpoint failed: {cj}"
    payload = {"username": username, "password": password}
    if cj.get("captchaEnabled", True):
        uuid_ = cj.get("uuid")
        assert uuid_ and cj.get("img"), f"captcha payload invalid: {cj}"
        raw = subprocess.run(
            ["docker", "exec", REDIS_CONTAINER, "redis-cli", "GET", f"captcha_codes:{uuid_}"],
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        ).stdout.strip()
        answer = json.loads(raw) if raw.startswith('"') else raw
        payload.update(code=answer, uuid=uuid_)
    r = requests.post(f"{API}/login", json=payload, timeout=10)
    assert r.status_code == 200, f"admin login HTTP {r.status_code}: {r.text[:200]}"
    body = r.json()
    assert body.get("code") == 200 and body.get("token"), f"admin login failed: {body}"
    return body["token"]


def pad_login(username: str, password: str) -> str:
    r = requests.post(
        f"{API}/education/pad/auth/login",
        json={"username": username, "password": password, "gradeNo": GRADE_NO, "classNo": CLASS_NO},
        timeout=10,
    )
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert body.get("code") == 200 and body.get("token"), f"pad login failed for {username}: {body}"
    return body["token"]


def register_pad_user(username: str, password: str, role_key: str) -> None:
    r = requests.post(
        f"{API}/education/pad/auth/register",
        json={
            "username": username,
            "password": password,
            "roleKey": role_key,
            "gradeNo": GRADE_NO,
            "classNo": CLASS_NO,
        },
        timeout=10,
    )
    assert r.status_code == 200, r.text[:200]
    body = r.json()
    assert body.get("code") == 200, f"register {username} failed: {body}"


def cleanup_prefix(prefix: str) -> None:
    users = f"SELECT user_id FROM sys_user WHERE user_name LIKE '{prefix}%'"
    posts = f"SELECT post_id FROM edu_forum_post WHERE author_id IN ({users})"
    hw = f"SELECT homework_id FROM edu_homework WHERE teacher_id IN ({users})"
    exams = f"SELECT exam_id FROM edu_exam WHERE teacher_id IN ({users})"
    sql = f"""
DELETE FROM edu_forum_reply WHERE author_id IN ({users}) OR post_id IN ({posts});
DELETE FROM edu_forum_post WHERE author_id IN ({users});
DELETE FROM edu_forum_read_state WHERE user_id IN ({users});
DELETE FROM edu_homework_submission WHERE student_id IN ({users}) OR homework_id IN ({hw});
DELETE FROM edu_homework WHERE teacher_id IN ({users});
DELETE FROM edu_exam_score WHERE student_id IN ({users}) OR exam_id IN ({exams});
DELETE FROM edu_exam WHERE teacher_id IN ({users});
DELETE FROM edu_teacher_task WHERE teacher_id IN ({users});
DELETE FROM edu_user_class_profile WHERE user_id IN ({users});
DELETE FROM sys_user_role WHERE user_id IN ({users});
DELETE FROM sys_user WHERE user_name LIKE '{prefix}%';
"""
    mysql_exec(sql)


@pytest.fixture(scope="session", autouse=True)
def _wait_services():
    wait_http(f"{API}/captchaImage", timeout=60)
    wait_http(f"{AI}/llm-status", timeout=30)


@pytest.fixture(scope="session")
def admin_token():
    return ruoyi_login(ADMIN_USER, ADMIN_PASS)


@pytest.fixture(scope="session")
def admin_info(admin_token):
    r, body = call("GET", "/getInfo", admin_token)
    assert is_ok((r, body)), body
    return body


@pytest.fixture(scope="session")
def accounts():
    """Create one temporary teacher and one temporary student, cleaned up at session end."""
    prefix = f"ci_{uuid.uuid4().hex[:5]}_"
    teacher_user = prefix + "t"
    student_user = prefix + "s"
    created = {"prefix": prefix, "teacher_user": teacher_user, "student_user": student_user}
    try:
        register_pad_user(teacher_user, TEST_PASS, "teacher")
        register_pad_user(student_user, TEST_PASS, "student")
        for key in ("teacher", "student"):
            uname = created[f"{key}_user"]
            token = pad_login(uname, TEST_PASS)
            r, info = call("GET", "/getInfo", token)
            assert is_ok((r, info)), info
            created[f"{key}_token"] = token
            created[f"{key}_id"] = info["user"]["userId"]
            created[f"{key}_nick"] = info["user"].get("nickName") or uname
            created[f"{key}_info"] = info
        yield created
    finally:
        cleanup_prefix(prefix)


@pytest.fixture()
def marker():
    return f"CI_TEST_{uuid.uuid4().hex[:10]}"
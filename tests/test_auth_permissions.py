import subprocess

import requests

from conftest import API, AI, call, is_denied, is_ok, headers


def test_public_captcha_and_health():
    r = requests.get(f"{API}/captchaImage", timeout=10)
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") == 200
    if body.get("captchaEnabled", True):
        assert body.get("uuid") and body.get("img")
    else:
        assert body.get("captchaEnabled") is False


def test_unauthorized_pad_endpoints():
    for path in [
        "/education/pad/homework/teacher",
        "/education/pad/teacher/tasks",
        "/education/pad/manager/scores",
        "/education/pad/forum/notice",
    ]:
        resp = call("GET", path)
        assert is_denied(resp), f"{path} expected 401, got {resp[1]}"


def test_login_roles_and_menus(accounts, admin_info, admin_token):
    assert "admin" in admin_info.get("roles", [])
    assert "teacher" in accounts["teacher_info"].get("roles", [])
    assert "student" in accounts["student_info"].get("roles", [])

    admin_routers = call("GET", "/getRouters", admin_token)[1]
    assert "/system" in str(admin_routers)

    for key in ("teacher", "student"):
        routers = call("GET", "/getRouters", accounts[f"{key}_token"])[1]
        assert routers.get("code") == 200
        assert "/system" not in str(routers), f"{key} should not see system management menus"


def test_system_user_list_permissions(accounts, admin_token):
    assert is_denied(call("GET", "/system/user/list"))
    assert is_denied(call("GET", "/system/user/list", accounts["teacher_token"]))
    assert is_denied(call("GET", "/system/user/list", accounts["student_token"]))
    r, body = call("GET", "/system/user/list", admin_token)
    assert is_ok((r, body))
    assert "rows" in body


def test_pad_role_permission_matrix(accounts, admin_token):
    teacher = accounts["teacher_token"]
    student = accounts["student_token"]

    # teacher-only endpoints
    for path in ["/education/pad/homework/teacher", "/education/pad/exam/teacher", "/education/pad/teacher/tasks", "/education/pad/teacher/scores"]:
        assert is_denied(call("GET", path)), f"{path} unauth"
        assert is_denied(call("GET", path, student)), f"{path} student"
        assert is_ok(call("GET", path, teacher)), f"{path} teacher"

    # student-only endpoints
    for path in ["/education/pad/homework/student", "/education/pad/exam/student", "/education/pad/student/scores"]:
        assert is_denied(call("GET", path, teacher)), f"{path} teacher"
        assert is_ok(call("GET", path, student)), f"{path} student"

    # management endpoints
    for path in ["/education/pad/manager/scores"]:
        assert is_denied(call("GET", path, teacher)), f"{path} teacher"
        assert is_denied(call("GET", path, student)), f"{path} student"
        assert is_ok(call("GET", path, admin_token)), f"{path} admin"

    # write operations forbidden for students, allowed for teacher/admin
    assert is_denied(call("POST", "/education/pad/homework", student, json={"title": "x", "content": "x"}))
    assert is_denied(call("POST", "/education/pad/exam", student, json={"title": "x", "totalScore": 100}))
    assert is_denied(call("POST", "/education/pad/manager/teacher-task", teacher, json={"title": "x"}))
    assert is_denied(call("POST", "/education/pad/review/ai-suggest", student, json={"targetAnswer": "x"}))


def test_ai_service_requires_auth_and_shape(admin_token):
    # Only the lightweight status endpoint is public; data and paid model calls are not.
    for path in ["/model-info", "/datasets", "/query?question=test"]:
        r = requests.get(f"{AI}{path}", timeout=20)
        assert r.status_code == 401, f"unauthenticated {path}: {r.status_code}"

    auth = headers(admin_token)
    for path in ["/model-info", "/datasets"]:
        r = requests.get(f"{AI}{path}", headers=auth, timeout=20)
        assert r.status_code == 200, f"{path}: {r.status_code} {r.text[:200]}"
    status = requests.get(f"{AI}/llm-status", timeout=10).json()
    assert "provider" in status and "onlineModelEnabled" in status
    model = requests.get(f"{AI}/model-info", headers=auth, timeout=20).json()
    assert model.get("status") == "success"


def test_ai_admin_operations_reject_teacher(accounts):
    auth = headers(accounts["teacher_token"])
    for method, path in [
        ("POST", "/rag-api/rebuild-index"),
        ("POST", "/train-prediction-model"),
        ("DELETE", "/datasets/1"),
    ]:
        r = requests.request(method, f"{AI}{path}", headers=auth, timeout=20)
        assert r.status_code == 403, f"teacher {method} {path}: {r.status_code}"

def test_ai_env_file_injected():
    key = subprocess.run(
        ["docker", "exec", "edu_ai", "printenv", "DASHSCOPE_API_KEY"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert key.returncode == 0 and key.stdout.strip(), "edu_ai 未注入 DASHSCOPE_API_KEY（检查 docker-compose env_file）"

    provider = subprocess.run(
        ["docker", "exec", "edu_ai", "printenv", "LLM_PROVIDER"],
        capture_output=True,
        text=True,
        timeout=15,
    ).stdout.strip()
    assert provider in ("local", "dashscope"), f"unexpected provider env: {provider!r}"
    status = requests.get(f"{AI}/llm-status", timeout=20).json()
    assert status.get("provider") == provider, f"provider mismatch: env={provider} status={status}"

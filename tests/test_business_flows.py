import requests

from conftest import API, AI, call, is_ok, headers


def field(item, *names):
    for n in names:
        if n in item:
            return item[n]
    return None


def test_homework_full_flow(accounts, marker):
    teacher = accounts["teacher_token"]
    student = accounts["student_token"]
    title = f"{marker} 作业"

    resp = call("POST", "/education/pad/homework", teacher, json={"title": title, "content": f"{marker} 作业内容"})
    assert is_ok(resp), resp[1]

    tlist = call("GET", "/education/pad/homework/teacher", teacher)[1]
    assert tlist.get("code") == 200
    hw = next((x for x in tlist.get("data", []) if field(x, "title") == title), None)
    assert hw, f"teacher homework list missing {title}: {tlist}"
    homework_id = field(hw, "homework_id", "homeworkId")

    slist = call("GET", "/education/pad/homework/student", student)[1]
    assert any(field(x, "homework_id", "homeworkId") == homework_id for x in slist.get("data", []))

    resp = call(
        "POST",
        f"/education/pad/homework/{homework_id}/submit",
        student,
        json={"answerContent": f"{marker} 学生作答"},
    )
    assert is_ok(resp), resp[1]

    subs = call("GET", "/education/pad/homework/submissions", teacher)[1]
    sub = next((x for x in subs.get("data", []) if field(x, "homework_id", "homeworkId") == homework_id), None)
    assert sub, f"submission not found: {subs}"
    submission_id = field(sub, "submission_id", "submissionId")

    resp = call(
        "POST",
        "/education/pad/homework/score",
        teacher,
        json={"submissionId": submission_id, "score": 88, "feedback": f"{marker} 作业评语"},
    )
    assert is_ok(resp), resp[1]

    mysubs = call("GET", "/education/pad/homework/submissions/student", student)[1]
    scored = next((x for x in mysubs.get("data", []) if field(x, "submission_id", "submissionId") == submission_id), None)
    assert scored and field(scored, "score") == 88
    assert marker in str(field(scored, "feedback") or "")


def test_exam_full_flow(accounts, admin_token, marker):
    teacher = accounts["teacher_token"]
    student = accounts["student_token"]
    title = f"{marker} 考试"

    resp = call(
        "POST",
        "/education/pad/exam",
        teacher,
        json={"title": title, "examTime": "2026-12-31T10:00:00.000+00:00", "totalScore": 100},
    )
    assert is_ok(resp), resp[1]

    tlist = call("GET", "/education/pad/exam/teacher", teacher)[1]
    exam = next((x for x in tlist.get("data", []) if field(x, "title") == title), None)
    assert exam, f"exam not found in teacher list: {tlist}"
    exam_id = field(exam, "exam_id", "examId")

    slist = call("GET", "/education/pad/exam/student", student)[1]
    assert any(field(x, "exam_id", "examId") == exam_id for x in slist.get("data", []))

    resp = call("POST", f"/education/pad/exam/{exam_id}/submit", student, json={"answerContent": f"{marker} 答卷"})
    assert is_ok(resp), resp[1]

    resp = call(
        "POST",
        "/education/pad/exam/score",
        teacher,
        json={
            "examId": exam_id,
            "studentId": accounts["student_id"],
            "studentName": accounts["student_nick"],
            "score": 91,
            "remark": f"{marker} 阅卷",
        },
    )
    assert is_ok(resp), resp[1]

    sscore = call("GET", "/education/pad/exam/score/student", student)[1]
    row = next((x for x in sscore.get("data", []) if field(x, "exam_id", "examId") == exam_id), None)
    assert row and field(row, "score") == 91

    tscore = call("GET", "/education/pad/exam/score/teacher", teacher)[1]
    assert tscore.get("code") == 200 and any(field(x, "exam_id", "examId") == exam_id for x in tscore.get("data", []))

    mang = call("GET", "/education/pad/manager/scores", admin_token)[1]
    assert mang.get("code") == 200 and "examScores" in mang


def test_admin_teacher_task_flow(accounts, admin_token, marker):
    title = f"{marker} 教师任务"
    resp = call(
        "POST",
        "/education/pad/manager/teacher-task",
        admin_token,
        json={
            "title": title,
            "content": f"{marker} 任务内容",
            "teacherId": accounts["teacher_id"],
            "teacherName": accounts["teacher_nick"],
            "dueTime": "2026-12-31T23:59:59.000+00:00",
        },
    )
    assert is_ok(resp), resp[1]
    tasks = call("GET", "/education/pad/teacher/tasks", accounts["teacher_token"])[1]
    assert tasks.get("code") == 200 and any(field(x, "title") == title for x in tasks.get("data", []))


def test_private_and_group_chat_flow(accounts, marker):
    teacher = accounts["teacher_token"]
    student = accounts["student_token"]

    contacts = call("GET", "/education/pad/chat/contacts", student)[1]
    assert contacts.get("code") == 200
    assert accounts["teacher_id"] in [field(x, "user_id", "userId", "id") for x in contacts.get("data", [])]

    resp = call(
        "POST",
        "/education/pad/chat/send",
        student,
        json={"peerUserId": accounts["teacher_id"], "content": f"{marker} 私聊消息"},
    )
    assert is_ok(resp), resp[1]
    msgs = call("GET", f"/education/pad/chat/messages?peerUserId={accounts['student_id']}", teacher)[1]
    assert msgs.get("code") == 200 and any(marker in str(field(x, "content")) for x in msgs.get("data", []))

    groups = call("GET", "/education/pad/chat/groups", student)[1]
    assert groups.get("code") == 200 and groups.get("data")
    group_id = field(groups["data"][0], "groupId", "group_id")
    assert group_id
    resp = call(
        "POST",
        "/education/pad/chat/group/send",
        student,
        json={"groupId": group_id, "content": f"{marker} 群聊消息"},
    )
    assert is_ok(resp), resp[1]
    gmsgs = call("GET", f"/education/pad/chat/group/messages?groupId={group_id}", teacher)[1]
    assert gmsgs.get("code") == 200 and any(marker in str(field(x, "content")) for x in gmsgs.get("data", []))


def test_forum_post_reply_visibility_and_notice(accounts, marker):
    teacher = accounts["teacher_token"]
    student = accounts["student_token"]
    title = f"{marker} 论坛帖子"

    resp = call(
        "POST",
        "/education/pad/forum/post",
        student,
        json={"title": title, "content": f"{marker} 内容", "targetRole": "teacher"},
    )
    assert is_ok(resp), resp[1]

    # 学生能看到自己发的帖子（此前 SQL 漏了 author_id 条件）
    slist = call("GET", "/education/pad/forum/posts", student)[1]
    post = next((x for x in slist.get("data", []) if field(x, "title") == title), None)
    assert post, f"student cannot see own post: {slist}"
    post_id = field(post, "post_id", "postId")

    # 教师能看到并按帖回复
    tlist = call("GET", "/education/pad/forum/posts", teacher)[1]
    assert any(field(x, "post_id", "postId") == post_id for x in tlist.get("data", []))
    resp = call("POST", f"/education/pad/forum/{post_id}/reply", teacher, json={"content": f"{marker} 老师回复"})
    assert is_ok(resp), resp[1]

    # 学生再次拉列表，应能看到回复（论坛修复验收点）
    slist2 = call("GET", "/education/pad/forum/posts", student)[1]
    post2 = next((x for x in slist2.get("data", []) if field(x, "post_id", "postId") == post_id), None)
    assert post2, "post missing after reply"
    replies = field(post2, "replies") or []
    assert any(marker in str(field(r, "content")) for r in replies), f"student cannot see teacher reply: {post2}"

    notice = call("GET", "/education/pad/forum/notice", student)[1]
    assert notice.get("code") == 200 and "unreadTotal" in notice
    read = call("POST", "/education/pad/forum/notice/read", student)
    assert is_ok(read), read[1]


def test_ai_review_suggestion(accounts, marker):
    resp = call(
        "POST",
        "/education/pad/review/ai-suggest",
        accounts["teacher_token"],
        json={
            "targetAnswer": f"{marker} 学生答案：三角形内角和为 180 度。",
            "exampleAnswer": "三角形内角和为 180 度",
            "exampleScore": 90,
            "maxScore": 100,
        },
    )
    assert is_ok(resp), resp[1]
    assert isinstance(resp[1].get("suggestedScore"), int)
    assert resp[1].get("suggestedFeedback")


def test_ai_score_prediction_endpoint(admin_token):
    payload = {
        "input_data": {
            "Hours_Studied": 20,
            "Attendance": 85,
            "Parental_Involvement": "High",
            "Access_to_Resources": "High",
            "Extracurricular_Activities": "Yes",
            "Sleep_Hours": 7,
            "Previous_Scores": 75,
            "Motivation_Level": "High",
            "Internet_Access": "Yes",
            "Tutoring_Sessions": 2,
            "Family_Income": "Medium",
            "Teacher_Quality": "High",
            "School_Type": "Public",
            "Peer_Influence": "Positive",
            "Physical_Activity": 3,
            "Learning_Disabilities": "No",
            "Parental_Education_Level": "College",
            "Distance_from_Home": "Near",
            "Gender": "Male",
        }
    }
    r = requests.post(f"{AI}/predict-score", json=payload, headers=headers(admin_token), timeout=30)
    assert r.status_code == 200, f"{r.status_code} {r.text[:300]}"
    body = r.json()
    assert body.get("status") == "success"
    score = body.get("predicted_score") or body.get("prediction") or (body.get("result") or {}).get("predicted_score")
    assert score is not None and 0 <= float(score) <= 100, body

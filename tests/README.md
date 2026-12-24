# education-platform 自动化测试

- 运行：`bash scripts/ci/test.sh`
- 范围：验证码登录、管理员/教师/学生权限矩阵与菜单隔离、Pad 作业/考试/审批任务流程、私聊/群聊、论坛发帖回复可见性、AI 批注建议、AI 服务 `/llm-status` `/model-info` `/datasets` `/predict-score`。
- 依赖：本机 `127.0.0.1:81` 服务、`edu_redis`（读取验证码用于管理员登录）、`edu_mysql`（测试结束清理测试账号与数据）。
- 可用环境变量：`EDU_BASE_URL`、`EDU_ADMIN_USER`（默认 zhiyu）、`EDU_ADMIN_PASS`。
- 每次运行用 `ci_<随机>_t` / `ci_<随机>_s` 注册临时教师和学生，结束后按用户名前缀清理全部关联数据；不会调用真实大模型（AI 服务仅测试状态与本地成绩预测接口）。
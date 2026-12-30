# 智能教育平台（Education Platform）

面向“管理端 + Pad 端（老师/学生）+ AI 服务”的一体化教育系统。

## 项目概览

本项目由三个核心子系统组成，职责严格分离：

- `frontend`：前端界面（主控端 + Pad 端入口与页面）
- `backend`：Spring Boot 业务后端（用户/权限/作业/考试/成绩/任务）
- `ai_service`：FastAPI AI 服务（RAG 检索问答、成绩预测、AI 批改）

### 技术架构图

```mermaid
flowchart LR
    U["统一入口"] --> M["主控端（管理界面）"]
    U --> P["Pad 端入口"]

    P --> L["登录/注册"]
    L --> T["老师端（frontend/src/views/education）"]
    L --> S["学生端（frontend/src/views/education）"]

    subgraph FE["前端层"]
      M
      T
      S
    end

    subgraph BE["Spring Boot（业务后端）"]
      B1["用户/角色/权限鉴权"]
      B2["作业/考试/成绩/任务"]
      B3["数据隔离（学校/班级/个人）"]
    end

    subgraph AI["FastAPI（AI 服务）"]
      A1["RAG 检索问答"]
      A2["成绩预测/AI 批改"]
    end

    M --> B1
    M --> B2
    T --> B1
    T --> B2
    S --> B1
    S --> B2
    T --> A1
    T --> A2
    S --> A1
    S --> A2
```

### 权限层级图

```mermaid
flowchart TB
    A["权限层级（高 -> 低）"] --> P0["总管理员（平台级）"]
    A --> P1["学校管理员（校级）"]
    A --> P2["老师（班级级）"]
    A --> P3["学生（个人级）"]

    P0 --> X1["查看所有学校所有班级成绩"]
    P0 --> X2["跨学校统计与监管"]
    P1 --> Y1["查看本学校所有班级成绩"]
    P1 --> Y2["管理本学校任务与运营"]
    P2 --> Z1["布置作业/考试"]
    P2 --> Z2["查看自己班级学生成绩"]
    P2 --> Z3["使用 AI 助手（RAG/预测）"]
    P3 --> W1["查看并提交自己的作业"]
    P3 --> W2["查看自己的考试成绩"]
    P3 --> W3["使用 AI 助手（RAG/预测）"]
```

### 角色与端能力

- 管理者（主控端）
  - 查看全局成绩
  - 创建老师任务与学生作业
  - 进入 Pad 业务入口
- 老师（Pad 端）
  - 发布作业/考试、批改、查看班级成绩
  - 使用 AI 能力（RAG、成绩预测、AI 批改）
- 学生（Pad 端）
  - 查看并提交作业、查看考试成绩
  - 使用 AI 能力（RAG、成绩预测）

## 目录结构

```text
.
├── frontend/                      # Vue3 前端
│   ├── src/views/education/       # 教师/学生 Pad 页面
│   ├── src/api/education/         # 教育模块 API
│   └── src/router/education/      # 教育模块路由
├── backend/                       # Spring Boot（若依 + 业务模块）
│   ├── ruoyi-admin/               # 启动模块
│   └── zhiyu/                     # 教育业务模块
├── ai_service/                    # FastAPI AI 服务
│   ├── main.py
│   ├── rag_service.py
│   ├── prediction_service.py
│   ├── database.py
│   └── config.py
└── deploy/sql/                    # SQL 脚本
```

## 技术栈

- 前端：Vue 3、Vite、Element Plus、Pinia、Axios
- 后端：Spring Boot 2.5.x、MyBatis、Redis、MySQL
- AI 服务：FastAPI、Pandas、Qdrant、Ollama（本地 `qwen3.5:4b`）、fastembed（`BAAI/bge-small-zh-v1.5`）、TensorFlow、scikit-learn（DashScope 仍可通过 `LLM_PROVIDER=dashscope` 切换）
- Python 环境管理：`uv`

## 安装与启动

### 1. 环境要求

- JDK 8+
- Maven 3.6+
- Node.js 18+
- Python 3.11+（建议）
- MySQL 5.7+/8.0+
- Redis

### 2. 数据库初始化

1. 创建数据库：`ry-vue`
2. 导入脚本：

```bash
mysql -uroot -p ry-vue < backend/sql/ry_20250522.sql
mysql -uroot -p ry-vue < deploy/sql/schema.sql
mysql -uroot -p ry-vue < deploy/sql/seed.sql
```

### 3. 启动后端（8080）

```bash
cd backend
mvn clean install -DskipTests
cd ruoyi-admin
mvn spring-boot:run
```

### 4. 启动 AI 服务（8000）

```bash
cd ai_service
uv sync
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. 启动前端（默认 80 或 Vite 默认端口）

```bash
cd frontend
npm install
npm run dev
```

## 使用示例

### 1. Pad 端登录/注册

- 路由：`/education/auth`
- 登录后进入：`/education/pad`

### 2. 成绩管理接口（后端）

```http
GET    /student/performance/list
GET    /student/performance/{id}
POST   /student/performance
PUT    /student/performance
DELETE /student/performance/{id}
```

### 3. RAG 接口（AI 服务）

```http
POST /upload-excel
GET  /query?question=如何提高数学成绩
GET  /rag-api/datasets
GET  /rag-api/datasets/{dataset_id}
DELETE /rag-api/datasets/{dataset_id}
```

### 4. 成绩预测接口（AI 服务）

```http
POST /train-prediction-model
POST /predict-score
GET  /model-info
```

## 配置说明

### 前端

- 环境变量：`frontend/.env.development`
- 代理：`frontend/vite.config.js`

### 后端

- 主配置：`backend/ruoyi-admin/src/main/resources/application.yml`
- 数据源：`backend/ruoyi-admin/src/main/resources/application-druid.yml`

### AI 服务

优先使用环境变量；未设置时会读取 `ai_service/.env`。

完整示例见根目录 `.env.example`，推荐配置：

```bash
# 生成模型通道：dashscope（通义千问 API）或 local（本机 OpenAI 兼容服务，如 Ollama）
LLM_PROVIDER=local
LOCAL_LLM_BASE_URL=http://host.docker.internal:11434/v1
LOCAL_LLM_MODEL=qwen3.5:4b
LOCAL_LLM_TIMEOUT=120
# 检索向量模型（fastembed 本地模型，512 维）
EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5

# 切回云端时使用
# LLM_PROVIDER=dashscope
# DASHSCOPE_API_KEY=your_api_key

# 数据库（二选一）
EDU_DATABASE_URL=mysql+pymysql://user:password@host:3306/ry-vue
# 或分项配置
EDU_DB_HOST=localhost
EDU_DB_PORT=3306
EDU_DB_NAME=ry-vue
EDU_DB_USER=root
EDU_DB_PASSWORD=your_password
```

## 代码规范约定

- 已启用根目录 `.editorconfig` 统一缩进与换行规范。
- 前端接口统一放在 `frontend/src/api`，页面禁止散写请求地址。
- 教师/学生页面统一维护在 `frontend/src/views/education`。
- 路由统一维护在 `frontend/src/router` 与 `frontend/src/router/education`。
- AI 推理逻辑仅在 `ai_service`，业务流程与权限逻辑仅在 `backend`。

## 界面主题规范

- 教育模块页面（`auth / pad / rag / prediction / screen`、主控登录页、注册页）统一使用 `frontend/src/assets/styles/pad-theme.scss` 中的 `--pad-*` CSS 变量，不再写死十六进制颜色或彩色渐变。
- 浅色变量定义在 `:root`，夜间变量定义在 `html.dark`；新增颜色必须同时补齐两套。
- 主色 `--pad-primary`（浅色 `#1f5fbf` / 夜间 `#5b8dee`），页面底色 `--pad-bg`，卡片 `--pad-card-bg`，`--pad-success` 仅用于成功语义。
- ECharts 图表颜色从 CSS 变量读取，并监听 `<html>` 的 `class` 变化自动重绘（示例见 `views/education/screen.vue`）。
- RAG 页面固定 `height: 100vh` 单屏布局，滚动只发生在 `.chat-stream` 和侧栏列表内部。

## 部署与自动化（R7000）

- 远程仓库 `origin` 指向 `/data/git/edu.git`；推送到 `main` 会触发 `/data/ci/pipeline.sh edu`：
  1. 质量门禁 `scripts/quality_gate.sh`（Maven 单测 + ruff + 前端 eslint + 生产构建）
  2. 构建镜像、启动容器、HTTP 健康检查
  3. `pytest tests` 接口回归；任一步失败自动回滚代码到上一提交
- 状态文件：`/data/ci/status/edu.status`；日志：`/data/ci/logs/edu-*.log`
- 访问入口：局域网 `http://r7000.local:81`，公网 `https://edu.nrydawang.shop`
- 演示账号：管理端 `zhiyu / Aa451145473`；Pad 老师 `t_g1c1 / 123456`；Pad 学生 `s_g1c1 / 123456`

## 贡献指南

1. Fork 并创建分支（建议命名：`feature/<name>`、`fix/<name>`）
2. 按模块提交：前端/后端/AI 服务改动分开
3. 提交前自检：
   - 前端：`npm run dev` 可启动
   - 后端：`mvn -q -DskipTests package` 通过
   - AI 服务：`uv run uvicorn main:app --reload` 可启动
4. 提交 PR，说明改动范围、影响角色（管理者/老师/学生）、验证步骤

## 故障排查

### 1. AI 服务无法访问大模型

- 检查 `DASHSCOPE_API_KEY` 是否配置
- 检查 `ai_service/.env` 是否生效
- 访问 `GET /llm-status` 查看在线模型状态

### 2. AI 服务数据库连接失败

- 优先检查 `EDU_DATABASE_URL` 是否正确
- 或检查 `EDU_DB_HOST/PORT/NAME/USER/PASSWORD`
- 确认 MySQL 已启动且库名存在

### 3. 前端调用接口 401/403

- 确认当前登录角色与目标页面权限匹配
- 清理本地 token 后重新登录

### 4. 上传文件失败

- RAG 仅支持：`.xlsx/.xls/.txt`
- 预测训练仅支持：`.csv`
- AI 批改图片仅支持常见图片格式（png/jpg/jpeg/webp/bmp/gif）

## License

本项目遵循仓库中既有开源协议与版权声明。

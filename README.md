# AI 招聘岗位自动采集与智能分析平台

这是一个用于求职作品集展示的 AI 自动化项目。

项目目标是自动采集招聘岗位信息，将岗位数据清洗后写入 PostgreSQL，并通过 AI 对岗位 JD 进行总结、技能提取和难度分析。后续会接入 Dify 工作流和 N8n 定时任务，实现自动采集、自动分析和自动入库。

## 技术栈

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Docker Compose
- requests
- 后续扩展：Playwright、Dify、N8n

## 目录结构

```text
ai-job-intelligence-platform/
├── app/
│   ├── main.py          # FastAPI 应用入口和接口定义
│   ├── config.py        # 项目配置
│   ├── db.py            # 数据库连接
│   ├── models.py        # SQLAlchemy 数据模型
│   ├── schemas.py       # Pydantic 接口数据格式
│   └── crud.py          # 数据库增删改查操作
├── scripts/
│   ├── seed_jobs.py     # 写入示例岗位数据
│   └── collect_jobs.py  # 模拟采集岗位并写入 API
├── docs/
│   ├── project-plan.md
│   ├── task-tracker.md
│   └── 4-week-plan.md
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 本地启动

使用 Docker Compose 启动 API 和 PostgreSQL：

```bash
docker compose up --build
```

启动后访问：

- API 文档：http://localhost:18080/docs
- 健康检查：http://localhost:18080/health

## 核心接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/health` | 健康检查 |
| POST | `/jobs` | 新增岗位 |
| GET | `/jobs` | 查询岗位列表 |
| GET | `/jobs/{job_id}` | 查询岗位详情 |
| POST | `/jobs/{job_id}/analysis` | 更新岗位 AI 分析结果 |

## 示例脚本

写入示例岗位：

```bash
python scripts/seed_jobs.py
```

运行模拟采集：

```bash
python scripts/collect_jobs.py
```

当前 `collect_jobs.py` 会模拟采集岗位数据，调用 `POST /jobs` 写入数据库，并输出采集日志。重复运行时，相同 `source_url` 的岗位会被识别为重复岗位，不会重复入库。

示例输出：

```text
采集开始
采集到 2 条岗位
重复跳过：FastAPI 后端开发工程师
重复跳过：AI 应用开发工程师
新增成功 0 条
重复跳过 2 条
失败 0 条
采集结束
```

## 当前进度

已完成：

- FastAPI 基础服务
- PostgreSQL 数据库连接
- 岗位数据模型
- 岗位新增、查询、详情接口
- AI 分析结果更新接口
- Docker Compose 启动
- 示例数据脚本
- 模拟采集脚本
- 基于 `source_url` 的岗位去重
- 采集日志统计

## 后续计划

- 完善接口文档和常见问题
- 增加 `learning_advice`、`resume_advice`、`analysis_status` 字段
- 编写本地模拟 AI 分析脚本
- 接入 Dify 工作流
- 接入 N8n 定时自动化
- 整理作品集截图和面试讲解材料

## 简历项目描述

独立开发 AI 招聘岗位自动采集与智能分析平台，使用 Python FastAPI 构建 API 服务，PostgreSQL 存储岗位数据，SQLAlchemy 管理数据模型，并通过 Docker Compose 实现 API 与数据库的一键启动。项目支持岗位采集脚本自动入库、基于 `source_url` 的岗位去重，以及 AI 分析结果写回接口。后续计划接入 Dify 对岗位 JD 进行技能提取、岗位总结和简历匹配分析，并使用 N8n 编排定时采集和分析流程。

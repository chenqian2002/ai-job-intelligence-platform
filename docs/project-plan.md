# AI 招聘岗位自动采集与智能分析平台完整项目方案

## 1. 项目定位

这个项目的目标是做一个适合作品集和面试展示的 AI 自动化项目：

- 自动采集招聘岗位信息
- 清洗岗位数据并写入 PostgreSQL
- 使用 AI 分析岗位 JD
- 提取技能关键词、岗位难度、学习建议和简历匹配建议
- 通过 FastAPI 提供查询和更新接口
- 后续接入 Dify 和 N8n，形成自动化工作流

一句话介绍：

> 我做了一个 AI 招聘岗位自动采集与智能分析平台，使用 FastAPI 构建后端接口，PostgreSQL 存储岗位数据，Docker Compose 实现一键部署。系统可以通过 Python 脚本或 Playwright 自动采集岗位信息，调用 Dify / 大模型分析 JD，提取技能关键词、岗位难度和学习建议，并通过 N8n 定时触发采集和分析流程。

---

## 2. 当前项目状态

目前已经完成：

- FastAPI 项目基础结构
- PostgreSQL 数据库连接
- SQLAlchemy 数据模型
- Docker Compose 启动 API + 数据库
- 新增岗位接口 `POST /jobs`
- 查询岗位接口 `GET /jobs`
- 查询详情接口 `GET /jobs/{job_id}`
- 更新 AI 分析接口 `POST /jobs/{job_id}/analysis`
- 示例数据脚本 `scripts/seed_jobs.py`
- 模拟采集脚本 `scripts/collect_jobs.py`

当前阶段：

> 第 1 阶段基本完成，正在进入第 2 阶段：岗位采集、去重和日志。

---

## 3. 技术栈

后端：

- Python
- FastAPI
- SQLAlchemy
- Pydantic

数据库：

- PostgreSQL

部署：

- Docker
- Docker Compose

自动化和 AI：

- Dify
- N8n
- 大模型 API

采集：

- requests
- BeautifulSoup / lxml
- Playwright

文档和作品集：

- README.md
- 架构图
- 接口截图
- N8n 工作流截图
- Dify 工作流截图

---

## 4. 系统架构

整体流程：

```text
招聘网站 / 示例数据 / 公开 API
        ↓
Python 采集脚本 collect_jobs.py
        ↓
FastAPI 后端接口
        ↓
PostgreSQL 数据库
        ↓
AI 分析模块 Dify / 大模型 API
        ↓
N8n 定时任务 / Webhook
        ↓
接口查询 / 作品集展示
```

核心数据流：

```text
采集岗位
    ↓
清洗字段
    ↓
去重判断
    ↓
写入 jobs 表
    ↓
AI 分析 JD
    ↓
更新分析字段
    ↓
通过 API 查询结果
```

---

## 5. 核心功能设计

### 5.1 岗位管理

接口：

```text
POST /jobs                    新增岗位
GET /jobs                     查询岗位列表
GET /jobs/{job_id}            查询岗位详情
POST /jobs/{job_id}/analysis  更新岗位 AI 分析结果
```

岗位字段：

```text
id               岗位 ID
title            岗位名称
company          公司名称
city             城市
salary           薪资
experience       经验要求
source_url       岗位来源链接
description      岗位 JD
ai_summary       AI 总结
skill_keywords   技能关键词
difficulty       岗位难度
created_at       创建时间
```

后续建议增加字段：

```text
learning_advice  学习建议
resume_advice    简历匹配建议
source           数据来源平台
status           分析状态：pending / analyzed / failed
```

---

### 5.2 岗位采集

当前已有：

```text
scripts/collect_jobs.py
```

当前版本是模拟采集，后续要升级成真实采集。

采集脚本应该包含：

```python
def fetch_jobs():
    """采集岗位数据"""


def save_job(job):
    """调用 FastAPI 保存岗位"""


def main():
    """执行完整采集流程"""
```

下一步要补：

- 采集日志
- 成功数量统计
- 失败数量统计
- 重复数量统计
- 异常原因打印

---

### 5.3 去重机制

真实采集一定会遇到重复岗位，所以必须加去重。

推荐规则：

```text
source_url 相同 -> 认为是同一岗位
```

备用规则：

```text
title + company + city 相同 -> 认为是同一岗位
```

实现方式：

1. 在 `crud.py` 增加：

```python
def get_job_by_source_url(db, source_url):
    ...
```

2. 在创建岗位时判断：

```text
如果 source_url 已存在 -> 返回已有岗位
如果不存在 -> 创建新岗位
```

3. 后续可以在数据库层增加唯一约束。

---

### 5.4 AI 分析

AI 分析目标：

输入岗位 JD：

```text
岗位描述 description
```

输出结构化结果：

```text
ai_summary       岗位总结
skill_keywords   技能关键词
difficulty       难度等级
learning_advice  学习建议
resume_advice    简历匹配建议
```

第一个版本可以先写本地模拟分析：

```python
def analyze_job(description):
    return {
        "ai_summary": "...",
        "skill_keywords": "...",
        "difficulty": "中等",
    }
```

第二个版本再接 Dify API。

---

### 5.5 Dify 接入

Dify 工作流设计：

```text
输入：岗位 JD
    ↓
大模型分析
    ↓
输出 JSON：总结、关键词、难度、学习建议、简历建议
```

Python 调用 Dify API：

```text
scripts/analyze_pending_jobs.py
```

流程：

```text
查询未分析岗位
    ↓
调用 Dify API
    ↓
解析分析结果
    ↓
调用 POST /jobs/{id}/analysis 写回数据库
```

---

### 5.6 N8n 自动化

N8n 工作流：

```text
定时触发 Cron
    ↓
HTTP Request 调用采集接口 / 执行采集脚本
    ↓
获取未分析岗位
    ↓
调用 Dify API
    ↓
调用 FastAPI 写回分析结果
    ↓
发送通知 / 记录日志
```

最终效果：

> 不需要手动运行脚本，系统每天自动采集岗位、自动分析、自动入库。

---

## 6. 推荐目录结构

```text
ai-job-intelligence-platform/
├─ app/
│  ├─ __init__.py
│  ├─ main.py
│  ├─ config.py
│  ├─ db.py
│  ├─ models.py
│  ├─ schemas.py
│  ├─ crud.py
│  └─ services/
│     ├─ ai_analyzer.py
│     └─ job_dedup.py
├─ scripts/
│  ├─ seed_jobs.py
│  ├─ collect_jobs.py
│  └─ analyze_pending_jobs.py
├─ docs/
│  ├─ architecture.md
│  ├─ api.md
│  ├─ deploy.md
│  └─ n8n-workflow.md
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
└─ README.md
```

---

## 7. 开发阶段规划

### 阶段 1：后端 + 数据库 + Docker

目标：跑通基础服务。

任务：

- FastAPI 项目结构
- PostgreSQL 数据库
- SQLAlchemy 模型
- 新增岗位接口
- 查询岗位接口
- 更新分析结果接口
- Docker Compose 一键启动

验收标准：

```text
docker compose up --build 能启动
GET /health 返回 ok
POST /jobs 能写入岗位
GET /jobs 能查询岗位
```

当前状态：基本完成。

---

### 阶段 2：采集脚本 + 去重 + 日志

目标：让项目更像真实采集系统。

任务：

- 完善 `collect_jobs.py`
- 增加岗位去重
- 增加采集日志
- 统计成功、失败、重复数量
- 保存异常信息

验收标准：

```text
运行 collect_jobs.py 可以写入岗位
重复运行不会重复插入相同岗位
终端能看到清晰日志
```

这是当前最应该做的阶段。

---

### 阶段 3：AI 分析模块

目标：让系统能分析岗位 JD。

任务：

- 增加学习建议字段
- 增加简历建议字段
- 写本地模拟 AI 分析函数
- 写 `analyze_pending_jobs.py`
- 调用接口写回分析结果

验收标准：

```text
未分析岗位可以被自动分析
/jobs/{id} 能看到 AI 分析结果
```

---

### 阶段 4：Dify 接入

目标：把模拟 AI 分析换成真实 Dify 工作流。

任务：

- 部署 Dify
- 创建 JD 分析工作流
- 配置模型 API
- Python 调用 Dify API
- 解析 Dify 返回结果
- 写回 FastAPI

验收标准：

```text
输入岗位 JD
Dify 返回结构化分析结果
结果写入 PostgreSQL
```

---

### 阶段 5：N8n 自动化

目标：让采集和分析自动运行。

任务：

- 部署 N8n
- 创建定时任务
- HTTP Request 调用 FastAPI
- 调用 Dify API
- 写入数据库
- 记录日志

验收标准：

```text
N8n 每天自动触发采集和分析
无需手动执行 Python 脚本
```

---

### 阶段 6：作品集整理

目标：把项目包装成能放进简历的作品。

任务：

- 完善 README
- 写部署文档
- 写接口文档
- 画架构图
- 准备截图
- 准备面试讲解话术

验收标准：

```text
别人 clone 项目后能按 README 启动
面试时能讲清项目架构、数据流和排错经验
```

---

## 8. 当前下一步任务清单

优先做：

1. 给岗位入库加去重
2. 给 `collect_jobs.py` 加日志和统计
3. 给 README 增加当前启动方式和接口说明
4. 增加 `learning_advice` 和 `resume_advice` 字段
5. 写 `scripts/analyze_pending_jobs.py`
6. 再考虑接 Dify
7. 最后接 N8n 自动化

当前最推荐马上做：

```text
岗位去重 + 采集日志
```

原因：真实采集之前必须解决重复数据，否则数据库很快会变脏。

---

## 9. 面试表达

可以这样介绍这个项目：

> 这是一个 AI 招聘岗位自动采集与智能分析平台。我使用 FastAPI 构建后端接口，PostgreSQL 存储岗位数据，SQLAlchemy 管理数据库模型，并用 Docker Compose 实现 API 和数据库的一键启动。系统支持岗位采集脚本自动入库，并能调用 AI 分析岗位 JD，提取技能关键词、岗位难度和学习建议。后续通过 N8n 定时触发采集和分析流程，通过 Dify 工作流完成结构化分析。

可以强调的能力：

- 会写 Python API
- 会用 PostgreSQL 存数据
- 会用 Docker Compose 部署服务
- 会写采集脚本
- 会排查端口、容器、依赖、数据库连接问题
- 能把 AI 能力接入业务流程
- 能整理项目文档和作品集

---

## 10. 一句话总结

这个项目是你 6 周学习路线里的地基项目。先把 Python、FastAPI、PostgreSQL、Docker、采集脚本跑通，再逐步接 Dify 和 N8n。不要急着追复杂功能，先把每一层做稳。

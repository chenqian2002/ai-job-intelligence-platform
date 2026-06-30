# 项目任务跟踪

这个文件用于记录本项目接下来要做的任务、当前状态和完成备注。

后续每次继续开发前，先阅读本文件，再决定下一步做什么。

状态说明：

- `TODO`：未开始
- `DOING`：正在做
- `DONE`：已完成
- `BLOCKED`：被问题卡住

---

## 当前项目目标

项目名称：

```text
AI 招聘岗位自动采集与智能分析平台
```

当前阶段：

```text
第 3 阶段：AI 分析和自动化
```

当前优先级：

```text
先把岗位采集脚本做稳，再进入 AI 分析、Dify、N8n。
```

---

## 已完成任务

### DONE 1. FastAPI 基础项目

完成内容：

- 创建 FastAPI 应用
- 实现健康检查接口 `GET /health`
- FastAPI 自动生成 `/docs` 接口文档

完成备注：

```text
已能通过 http://localhost:18080/health 检查服务状态。
```

---

### DONE 2. PostgreSQL 数据库连接

完成内容：

- 创建 `app/config.py`
- 创建 `app/db.py`
- 使用 SQLAlchemy 连接 PostgreSQL
- 使用 Docker Compose 提供数据库服务

完成备注：

```text
数据库通过 docker-compose.yml 中的 db 服务启动。
API 容器内使用 db:5432 连接数据库。
```

---

### DONE 3. 岗位数据模型和接口格式

完成内容：

- 创建 `app/models.py`
- 创建 `app/schemas.py`
- 定义 jobs 表字段
- 定义 `JobCreate`
- 定义 `JobRead`
- 定义 `JobAnalysisUpdate`

完成备注：

```text
models.py 负责数据库表结构。
schemas.py 负责接口请求和返回格式。
```

---

### DONE 4. 岗位基础接口

完成内容：

- `POST /jobs` 新增岗位
- `GET /jobs` 查询岗位列表
- `GET /jobs/{job_id}` 查询岗位详情
- `POST /jobs/{job_id}/analysis` 更新 AI 分析结果

完成备注：

```text
已通过 seed_jobs.py 写入示例岗位。
已能查询岗位列表和岗位详情。
```

---

### DONE 5. Docker Compose 启动

完成内容：

- 创建 `Dockerfile`
- 创建 `docker-compose.yml`
- API 服务和 PostgreSQL 数据库可以一起启动
- API 对外端口使用 `18080`

完成备注：

```text
浏览器访问 http://localhost:18080/docs 可以打开接口文档。
```

---

### DONE 6. 示例数据脚本

完成内容：

- 创建 `scripts/seed_jobs.py`
- 写入两条示例岗位
- 调用 `POST /jobs` 保存到数据库

完成备注：

```text
运行 python scripts/seed_jobs.py 后，数据库中会出现示例岗位。
```

---

### DONE 7. 模拟采集脚本初版

完成内容：

- 创建 `scripts/collect_jobs.py`
- 模拟采集岗位数据
- 调用 `POST /jobs` 写入数据库

完成备注：

```text
当前还是模拟数据，不是真实网站采集。
后续真实采集时主要改 fetch_jobs()。
```

---

## 当前正在做

### DONE 8. 岗位去重

目标：

```text
重复运行 collect_jobs.py 时，相同 source_url 的岗位不重复入库。
```

需要完成：

- `crud.py` 增加 `get_job_by_source_url()`
- `main.py` 创建岗位前先查 `source_url`
- 如果已存在，返回已有岗位
- 如果不存在，创建新岗位
- 测试重复运行 `collect_jobs.py`

当前备注：

```text
crud.py 中已经添加 get_job_by_source_url()。
main.py 已在 create_job() 中按 source_url 查询已有岗位。
2026-06-20 重复运行 collect_jobs.py，返回的仍是 id=3 和 id=4，说明相同 source_url 不会重复入库。
```

---

## 下一步任务

### DONE 9. 修正 collect_jobs.py 格式

目标：

```text
保证采集脚本格式统一、注释清楚、可以稳定运行。
```

需要完成：

- 统一代码空格
- 保留中文注释
- 确保所有字符串完整
- 确保 `python scripts/collect_jobs.py` 可以运行

完成后备注：

```text
2026-06-20 已统一 collect_jobs.py 的空格、缩进、函数结构和中文注释。
```

---

### DONE 10. 给 collect_jobs.py 增加采集日志

目标：

```text
运行采集脚本后，能清楚看到采集结果。
```

需要输出：

- 采集开始
- 采集到几条岗位
- 新增成功几条
- 重复跳过几条
- 失败几条
- 失败原因
- 采集结束

完成后备注：

```text
2026-06-20 已增加采集开始、采集数量、新增成功、重复跳过、失败数量、失败原因和采集结束日志。
```

---

### DONE 11. 完善 README

目标：

```text
让别人可以根据 README 启动和理解项目。
```

需要补充：

- 项目介绍
- 技术栈
- 目录结构
- 启动方式
- 接口说明
- 示例脚本
- 常见问题

完成后备注：

```text
2026-06-20 已补充项目介绍、技术栈、目录结构、启动方式、接口说明、示例脚本、当前进度、后续计划和简历项目描述。
```

---

### DONE 12. 增加 AI 分析字段

目标：

```text
让 AI 分析结果更适合作品集展示。
```

建议新增字段：

- `learning_advice`：学习建议
- `resume_advice`：简历匹配建议
- `analysis_status`：分析状态

涉及文件：

- `app/models.py`
- `app/schemas.py`
- `app/crud.py`
- `app/main.py`

完成后备注：

```text
2026-06-22 已在 models.py、schemas.py、crud.py 中添加 learning_advice、resume_advice、analysis_status 字段。main.py 的 POST /jobs/{id}/analysis 接口已支持更新。
```

---

### DONE 13. 写 AI 分析脚本

目标：

```text
自动分析还没有 AI 结果的岗位。
```

建议文件：

```text
scripts/analyze_pending_jobs.py
```

第一版先做本地模拟分析，不直接接 Dify。

完成后备注：

```text
2026-06-22 已创建 scripts/analyze_pending_jobs.py，接入大模型 API 进行 JD 分析，支持提取技能关键词、判断难度、生成学习建议和简历建议。
```

---

### TODO 14. 接入 Dify

目标：

```text
使用 Dify 工作流分析岗位 JD。
```

需要完成：

- 部署 Dify
- 创建 JD 分析工作流
- 配置模型 API
- Python 调用 Dify API
- 分析结果写回 FastAPI

完成后备注：

```text
待填写。
```

---

### TODO 15. 接入 N8n

目标：

```text
让采集和分析自动定时执行。
```

工作流：

```text
定时触发 -> 调用采集 -> 调用分析 -> 写回数据库 -> 记录日志
```

完成后备注：

```text
待填写。
```

---

## 每次继续开发前检查

每次继续开发前先做：

1. 阅读本文件
2. 确认当前 `DOING` 任务
3. 检查相关代码当前状态
4. 完成任务后把状态改为 `DONE`
5. 在任务后面写完成备注

---

## 最近一次备注

```text
2026-06-22：已完成 AI 分析字段（12）和 AI 分析脚本（13）。下一步建议接入 Dify 工作流（14）或 N8n 定时自动化（15）。
```

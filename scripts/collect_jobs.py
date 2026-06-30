import requests  # 导入 requests，用来调用我们的 FastAPI 接口

API_URL = "http://localhost:18080/jobs"  # 新增岗位接口地址


def fetch_jobs() -> list[dict]:
    """模拟采集岗位数据，后续真实采集时主要改这个函数。"""
    return [
        {
            "title": "FastAPI 后端开发工程师",
            "company": "未来智能科技",
            "city": "北京",
            "salary": "15K-25K",
            "experience": "1-3年",
            "source_url": "https://example.com/jobs/fastapi-backend",
            "description": "负责使用 FastAPI、PostgreSQL、Docker 构建企业内部业务系统，要求熟悉 RESTful API、SQLAlchemy 和接口调试。",
        },
        {
            "title": "AI 应用开发工程师",
            "company": "智云数据",
            "city": "深圳",
            "salary": "18K-30K",
            "experience": "3-5年",
            "source_url": "https://example.com/jobs/ai-app",
            "description": "负责接入大模型 API，构建 AI 助手、知识库问答和自动化工作流，熟悉 Python、Dify、N8n、向量数据库优先。",
        },
    ]


def fetch_existing_source_urls() -> set[str]:
    """读取数据库中已经存在的岗位来源链接，用来判断重复岗位。"""
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    jobs = response.json()
    return {job["source_url"] for job in jobs if job.get("source_url")}


def save_job(job: dict) -> dict:
    """保存单条岗位到后端 API。"""
    response = requests.post(API_URL, json=job, timeout=10)
    response.raise_for_status()
    return response.json()


def main() -> None:
    """执行完整采集流程，并输出采集统计日志。"""
    print("采集开始")

    jobs = fetch_jobs()
    print(f"采集到 {len(jobs)} 条岗位")

    success_count = 0
    duplicate_count = 0
    failed_count = 0
    failed_reasons: list[str] = []

    try:
        existing_source_urls = fetch_existing_source_urls()
    except requests.RequestException as error:
        print(f"读取已有岗位失败：{error}")
        print("采集结束")
        return

    for job in jobs:
        title = job.get("title", "未知岗位")
        source_url = job.get("source_url")

        if source_url and source_url in existing_source_urls:
            duplicate_count += 1
            print(f"重复跳过：{title}")
            continue

        try:
            saved_job = save_job(job)
            success_count += 1
            if saved_job.get("source_url"):
                existing_source_urls.add(saved_job["source_url"])
            print(f"新增成功：{saved_job['id']} - {saved_job['title']}")
        except requests.RequestException as error:
            failed_count += 1
            failed_reasons.append(f"{title}：{error}")
            print(f"新增失败：{title}")

    print(f"新增成功 {success_count} 条")
    print(f"重复跳过 {duplicate_count} 条")
    print(f"失败 {failed_count} 条")

    if failed_reasons:
        print("失败原因：")
        for reason in failed_reasons:
            print(f"- {reason}")

    print("采集结束")


if __name__ == "__main__":
    main()

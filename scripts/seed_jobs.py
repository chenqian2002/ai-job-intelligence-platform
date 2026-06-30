import requests  # 导入 requests，用来调用本地 API

API_URL = "http://localhost:18080/jobs"  # Docker 映射后的本机 API 地址

sample_jobs = [
    {
        "title": "AI 自动化工程师",
        "company": "示例科技",
        "city": "上海",
        "salary": "12K-18K",
        "experience": "1-3年",
        "source_url": "https://example.com/jobs/1",
        "description": "负责使用 Python、Dify、N8n、Docker 搭建企业内部自动化流程，能够处理 API 对接、数据库存储和日志排查。",
    },
    {
        "title": "Python 数据采集工程师",
        "company": "数据智能公司",
        "city": "杭州",
        "salary": "10K-16K",
        "experience": "不限",
        "source_url": "https://example.com/jobs/2",
        "description": "负责使用 requests、Playwright 采集公开网页数据，清洗后写入 PostgreSQL，并维护定时任务和异常日志。",
    },
]

for job in sample_jobs:
    response = requests.post(API_URL, json=job, timeout=10)  # 调用新增岗位接口
    response.raise_for_status()  # 如果接口报错，直接抛出异常
    print(response.json())  # 打印接口返回结果

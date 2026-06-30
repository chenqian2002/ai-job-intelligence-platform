import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import requests
from app.config import settings

API_URL = "http://localhost:18080"  # API 地址，Docker 映射后的本地地址


# 技能词库，用来在 JD 里做关键词匹配
# 后续接入 Dify 后可以去掉这个列表，让 AI 自己提取
SKILL_POOL = [
    "Python",       # 编程语言
    "FastAPI",      # Web 框架
    "Docker",       # 容器
    "PostgreSQL",   # 数据库
    "SQLAlchemy",   # ORM
    "Dify",         # AI 工作流平台
    "N8n",          # 自动化平台
    "Playwright",   # 浏览器自动化
    "Redis",        # 缓存
    "Linux",        # 操作系统
    "Git",          # 版本控制
    "API",          # 接口设计
    "Celery",       # 任务队列
    "RabbitMQ",     # 消息队列
    "MongoDB",      # NoSQL 数据库
    "AWS",          # 云服务
    "Kubernetes",   # 容器编排
]


def analyze_jd(description: str) -> dict:
    
    """调用大模型 API 分析岗位 JD"""
    prompt = f"""你是一个招聘分析专家。请分析以下岗位 JD，返回 JSON 格式。

岗位 JD：
{description}

请严格返回以下 JSON 格式，不要有其他内容：
{{
  "ai_summary": "岗位总结，一句话",
  "skill_keywords": "技能1, 技能2, 技能3",
  "difficulty": "初级/中级/高级",
  "learning_advice": "学习建议",
  "resume_advice": "简历建议"
}}"""
    payload = {
        "model": "mimo-v2.5-pro",  # 改成你的中转站支持的模型名
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1
    }
    headers={
        "Authorization": f"Bearer {settings.llm_api_key}",
        "Content-Type": "application/json"
    }
    response = requests.post(settings.llm_api_url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    result = response.json()
    content = result["choices"][0]["message"]["content"]

    analysis = json.loads(content)

    analysis["analysis_status"] = "analyzed"

    return analysis

    # # 在 JD 里找匹配的技能词，不区分大小写
    # matched = [w for w in SKILL_POOL if w.lower() in description.lower()]

    # # 根据匹配到的技能数量判断岗位难度
    # # 2 个以内：初级，4 个以内：中级，5 个以上：高级
    # difficulty = "初级" if len(matched) <= 2 else "中级" if len(matched) <= 4 else "高级"

    # # 返回结构化的分析结果
    # return {
    #     "ai_summary": f"该岗位需要 {', '.join(matched)} 等技能。",        # 岗位总结
    #     "skill_keywords": ", ".join(matched),                            # 技能关键词，逗号分隔
    #     "difficulty": difficulty,                                         # 岗位难度
    #     "learning_advice": f"建议重点学习 {', '.join(matched[:3])}。",     # 学习建议，取前 3 个技能
    #     "resume_advice": f"简历中突出 {', '.join(matched[:2])} 项目经验。", # 简历建议，取前 2 个技能
    #     "analysis_status": "analyzed",                                   # 分析状态改为已分析
    # }


def fetch_pending_jobs() -> list[dict]:
    """从 API 获取所有待分析的岗位"""

    # 调用 GET /jobs 接口获取所有岗位
    response = requests.get(f"{API_URL}/jobs", timeout=10)
    response.raise_for_status()  # 如果接口报错，直接抛出异常

    # 过滤出 analysis_status 为 pending 的岗位
    return [j for j in response.json() if j.get("analysis_status") == "pending"]


def submit_analysis(job_id: int, analysis: dict) -> dict:
    """把分析结果提交到 API，写入数据库"""

    # 调用 POST /jobs/{id}/analysis 接口更新分析结果
    response = requests.post(f"{API_URL}/jobs/{job_id}/analysis", json=analysis, timeout=10)
    response.raise_for_status()  # 如果接口报错，直接抛出异常
    return response.json()       # 返回更新后的岗位数据


def main():
    """主流程：获取待分析岗位 -> 逐条分析 -> 逐条写回"""

    print("开始分析")  # 开始日志

    # 第一步：获取所有待分析的岗位
    pending = fetch_pending_jobs()
    print(f"待分析岗位 {len(pending)} 条")  # 打印待分析数量

    # 统计变量
    success = 0  # 分析成功数量
    failed = 0   # 分析失败数量

    # 第二步：逐条分析每个岗位
    for job in pending:
        title = job.get("title", "未知岗位")  # 岗位名称，取不到就显示"未知岗位"
        description = job.get("description", "")  # JD 内容，取不到就用空字符串
        job_id = job["id"]  # 岗位 ID，用来调用更新接口

        try:
            # 调用分析函数，得到分析结果
            analysis = analyze_jd(description)

            # 调用 API 把分析结果写入数据库
            submit_analysis(job_id, analysis)

            # 记录成功
            success += 1
            print(f"分析成功：{job_id} - {title}")

        except Exception as e:
            # 记录失败
            failed += 1
            print(f"分析失败：{title}，原因：{e}")

    # 第三步：打印统计结果
    print(f"分析成功 {success} 条")
    print(f"分析失败 {failed} 条")
    print("分析结束")  # 结束日志


# 确保这个脚本直接运行时才执行 main()，被其他文件导入时不执行
if __name__ == "__main__":
    main()

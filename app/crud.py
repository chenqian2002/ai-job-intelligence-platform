from sqlalchemy import select  # 导入 select，用来写查询语句
from sqlalchemy.orm import Session  # 导入 Session，表示一次数据库会话

from app import models, schemas  # 导入数据库模型和接口数据格式
from datetime import datetime
from sqlalchemy import select, func


def get_job_stats(db: Session) -> dict:
    """返回岗位整体统计信息。"""
    total_jobs_stmt = select(func.count(models.Job.id))
    pending_stmt = select(func.count(models.Job.id)).where(models.Job.analysis_status == "pending")
    analyzed_stmt = select(func.count(models.Job.id)).where(models.Job.analysis_status == "analyzed")
    total_logs_stmt = select(func.count(models.CrawlLog.id))

    total_jobs = db.scalar(total_jobs_stmt) or 0
    pending = db.scalar(pending_stmt) or 0
    analyzed = db.scalar(analyzed_stmt) or 0
    total_logs = db.scalar(total_logs_stmt) or 0

    return {
        "total_jobs": total_jobs,
        "pending_jobs": pending,
        "analyzed_jobs": analyzed,
        "total_crawl_logs": total_logs,
    }


def create_job(db: Session, job: schemas.JobCreate) -> models.Job:  # 创建一条岗位数据
    db_job = models.Job(**job.model_dump())  # 将接口数据转换成数据库模型对象
    db.add(db_job)  # 添加到数据库会话
    db.commit()  # 提交事务，保存到数据库
    db.refresh(db_job)  # 刷新对象，获取数据库生成的 ID 和创建时间等字段
    return db_job  # 返回创建的岗位对象


def list_jobs(db: Session, keyword: str | None = None, city: str | None = None, skill: str | None = None) -> list[models.Job]:  # 查询岗位列表，可选关键词
    stmt = select(models.Job).order_by(models.Job.created_at.desc())  # 查询岗位表，按创建时间倒序排序
    if keyword:  # 如果用户传了关键词
        stmt = stmt.where(models.Job.title.contains(keyword))  # 在岗位名称里模糊匹配关键词
    if city:
        stmt=stmt.where(models.Job.city==city)#精确准备
    if skill:
        stmt = stmt.where(models.Job.description.contains(skill))  # 在 JD 里模糊匹配技能
    
   
    return list(db.scalars(stmt))  # 执行查询，把结果转成列表返回


def get_job_by_source_url(db: Session, source_url: str) -> models.Job | None:  # 根据岗位来源链接查询单条数据
    stmt = select(models.Job).where(models.Job.source_url == source_url)  # 查询岗位表，匹配来源链接
    return db.scalars(stmt).first()  # 执行查询，返回第一个匹配的 Job 对象，找不到返回 None


def get_job(db: Session, job_id: int) -> models.Job | None:  # 根据岗位 ID 查询单条数据
    return db.get(models.Job, job_id)  # 找到就返回 Job 对象，找不到返回 None


def update_job_analysis(
    db: Session,
    job: models.Job,
    analysis: schemas.JobAnalysisUpdate,
) -> models.Job:  # 更新某个岗位的 AI 分析结果
    job.ai_summary = analysis.ai_summary  # 更新岗位总结
    job.skill_keywords = analysis.skill_keywords  # 更新技能关键词
    job.difficulty = analysis.difficulty  # 更新难度等级
    job.learning_advice = analysis.learning_advice
    job.resume_advice = analysis.resume_advice
    job.analysis_status = analysis.analysis_status
    db.commit()  # 提交事务，保存到数据库
    db.refresh(job)  # 刷新对象，获取最新数据
    return job  # 返回更新后的岗位对象

def create_crawl_log(db: Session, source: str) -> models.CrawlLog:
    log = models.CrawlLog(source=source, status="running")
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def finish_crawl_log(
    db: Session,
    log: models.CrawlLog,
    total_pages: int,
    total_records: int,
    success_count: int,
    failed_count: int,
    status: str = "finished",
) -> models.CrawlLog:
    log.end_time = datetime.utcnow()
    log.total_pages = total_pages
    log.total_records = total_records
    log.success_count = success_count
    log.failed_count = failed_count
    log.status = status
    db.commit()
    db.refresh(log)
    return log


def get_crawl_log(db: Session, log_id: int) -> models.CrawlLog | None:
    # 根据日志 ID 查询单条日志，找不到返回 None
    return db.get(models.CrawlLog, log_id)


def list_crawl_logs(db: Session) -> list[models.CrawlLog]:
    # 查询所有采集日志，按开始时间倒序，最新的在前面
    #写语句
    stmt = select(models.CrawlLog).order_by(models.CrawlLog.start_time.desc())
    #执行语句
    return list(db.scalars(stmt))
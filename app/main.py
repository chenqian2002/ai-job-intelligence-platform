from fastapi import Depends, FastAPI, HTTPException  # 导入 FastAPI 相关工具
from sqlalchemy.orm import Session  # 导入数据库会话类型

from app import crud, models, schemas  # 导入数据库操作、数据库模型、接口数据格式
from app.db import Base, engine, get_db  # 导入数据库基类、数据库引擎、获取数据库连接的方法

Base.metadata.create_all(bind=engine)  # 创建数据库表，如果表已经存在就不做任何操作

app = FastAPI(title="AI Job Intelligence Platform")  # 创建 FastAPI 应用

@app.get("/health")  # 定义健康检查接口
def health_check():
    return {"status": "ok"}  # 返回服务正常状态


@app.post("/jobs", response_model=schemas.JobRead)  # 定义创建岗位的接口，返回数据格式是 JobRead
def create_job(job: schemas.JobCreate, db: Session = Depends(get_db)):
    if job.source_url:  # 如果数据库里已经存在相同来源链接的岗位，就直接返回已有岗位
        existing_job = crud.get_job_by_source_url(db, job.source_url)
        if existing_job:
            return existing_job  # 如果岗位已经存在，就直接返回现有岗位数据

    return crud.create_job(db, job)  # 调用 crud.py 里的新增岗位函数


@app.get("/jobs", response_model=list[schemas.JobRead])  # 定义查询岗位列表的接口，返回数据格式是 JobRead 的列表
def list_jobs(
    keyword: str | None = None,
    city: str | None = None,
    skill: str | None = None,
    db: Session = Depends(get_db),
):
    return crud.list_jobs(db, keyword, city, skill) # 调用 crud.py 里的查询岗位列表函数


@app.get("/jobs/{job_id}", response_model=schemas.JobRead)  # 定义查询单个岗位的接口，返回数据格式是 JobRead
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = crud.get_job(db, job_id)  # 根据 ID 查询岗位
    if not job:  # 如果找不到岗位，就返回 404 错误
        raise HTTPException(status_code=404, detail="Job not found")
    return job  # 返回查询到的岗位对象


@app.post("/jobs/{job_id}/analysis", response_model=schemas.JobRead)  # 定义更新岗位 AI 分析结果的接口
def update_analysis(
    job_id: int,
    analysis: schemas.JobAnalysisUpdate,
    db: Session = Depends(get_db),
):
    job = crud.get_job(db, job_id)  # 先查询岗位对象是否存在
    if not job:  # 如果找不到岗位，就返回 404 错误
        raise HTTPException(status_code=404, detail="Job not found")
    return crud.update_job_analysis(db, job, analysis)  # 调用 crud.py 里的更新函数

@app.post("/crawl-logs", response_model=schemas.CrawlLogRead)
def api_create_crawl_log(log: schemas.CrawlLogCreate, db: Session = Depends(get_db)):
    # 创建一条新的采集日志，状态先设为 running
    return crud.create_crawl_log(db, log.source)

@app.post("/crawl-logs/{log_id}/finish", response_model=schemas.CrawlLogRead)
def api_finish_crawl_log(log_id: int, log_update: schemas.CrawlLogRead, db: Session = Depends(get_db)):
    db_log = crud.get_crawl_log(db, log_id)
    if not db_log:
        raise HTTPException(status_code=404, detail="Crawl log not found")
    return crud.finish_crawl_log(
        db,
        db_log,
        total_pages=log_update.total_pages,
        total_records=log_update.total_records,
        success_count=log_update.success_count,
        failed_count=log_update.failed_count,
        status=log_update.status,
    )

@app.get("/crawl-logs", response_model=list[schemas.CrawlLogRead])
def api_list_crawl_logs(db: Session = Depends(get_db)):
    # 查询所有采集日志，按开始时间倒序排列
    return crud.list_crawl_logs(db)

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    return crud.get_job_stats(db)

from datetime import datetime  # 导入时间类型，用来记录岗位创建时间

from sqlalchemy import DateTime, Integer, String, Text  # 导入数据库字段类型
from sqlalchemy.orm import Mapped, mapped_column  # 导入 SQLAlchemy 2.0 的字段声明方式

from app.db import Base  # 导入数据库模型基类，所有表模型都要继承它


class Job(Base):  # 定义岗位表模型
    __tablename__ = "jobs"  # 指定数据库表名叫 jobs

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)  # 主键 ID，自增，用来唯一标识一条岗位
    title: Mapped[str] = mapped_column(String(200), index=True)  # 岗位名称，例如 Python 工程师
    company: Mapped[str] = mapped_column(String(200), index=True)  # 公司名称，例如 ABC 公司
    city: Mapped[str] = mapped_column(String(100), index=True)  # 城市，例如 北京
    salary: Mapped[str | None] = mapped_column(String(100), nullable=True)  # 薪资，可为空
    experience: Mapped[str | None] = mapped_column(String(100), nullable=True)  # 经验要求，可为空
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)  # 岗位来源链接，可为空
    description: Mapped[str] = mapped_column(Text)  # 岗位描述，也就是 JD 内容
    education: Mapped[str|None]=mapped_column(String(100), nullable=True)  # 学历要求，可为空
    
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)  # AI 生成的岗位总结，可为空
    skill_keywords: Mapped[str | None] = mapped_column(Text, nullable=True)  # AI 提取的技能关键词，可为空
    difficulty: Mapped[str | None] = mapped_column(String(50), nullable=True)  # AI 判断的岗位难度，可为空
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)  # 岗位创建时间，默认为当前时间
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 更新时间，修改时自动更新
    learning_advice: Mapped[str | None] = mapped_column(Text, nullable=True)
    resume_advice: Mapped[str | None] = mapped_column(Text, nullable=True)
    analysis_status: Mapped[str] = mapped_column(String(50), default="pending")



class CrawlLog(Base):
    __tablename__ = "crawl_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    source: Mapped[str] = mapped_column(String(200))
    start_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    total_pages: Mapped[int] = mapped_column(Integer, default=0)
    total_records: Mapped[int] = mapped_column(Integer, default=0)
    success_count: Mapped[int] = mapped_column(Integer, default=0)
    failed_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(50), default="running")
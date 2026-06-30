from datetime import datetime  # 导入时间类型，用来描述返回数据里的创建时间

from pydantic import BaseModel  # 导入 Pydantic 基类，用来定义接口数据格式


class JobCreate(BaseModel):  # 创建岗位时，前端或脚本需要提交的数据格式
    title: str  # 岗位名称
    company: str  # 公司名称
    city: str  # 工作城市
    salary: str | None = None  # 薪资，可不填
    experience: str | None = None  # 经验要求，可不填
    source_url: str | None = None  # 岗位来源链接，可不填
    description: str  # 岗位描述，必填
    education: str | None = None  # 学历要求，可不填


class JobRead(JobCreate):  # 查询岗位时，接口返回的数据格式，继承 JobCreate 的字段
    id: int  # 岗位 ID
    ai_summary: str | None = None  # AI 分析后的岗位总结
    skill_keywords: str | None = None  # AI 提取的技能关键词
    difficulty: str | None = None  # 岗位难度
    created_at: datetime  # 创建时间
    updated_at: datetime | None = None  # 更新时间
    learning_advice: str | None = None
    resume_advice: str | None = None
    analysis_status: str = "pending"

    model_config = {"from_attributes": True}  # 允许 Pydantic 从 SQLAlchemy 模型对象中读取字段


class JobAnalysisUpdate(BaseModel):  # 更新 AI 分析结果时，提交的数据格式
    ai_summary: str  # 岗位总结
    skill_keywords: str  # 技能关键词
    difficulty: str  # 难度等级
    learning_advice: str | None = None
    resume_advice: str | None = None
    analysis_status: str = "analyzed"

class CrawlLogRead(BaseModel):
    id: int
    source: str
    start_time: datetime
    end_time: datetime | None = None
    total_pages: int
    total_records: int
    success_count: int
    failed_count: int
    status: str

    model_config = {"from_attributes": True}

class CrawlLogCreate(BaseModel):
    source: str
    status: str = "running"
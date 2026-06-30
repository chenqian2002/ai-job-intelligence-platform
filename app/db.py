from sqlalchemy import create_engine  # 导入创建数据库连接引擎的方法
from sqlalchemy.orm import DeclarativeBase, sessionmaker  # 导入模型基类和数据库会话工厂

from app.config import settings  # 导入项目配置

engine = create_engine(settings.database_url)  # 根据配置里的数据库地址创建连接引擎
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)  # 创建数据库会话工厂


class Base(DeclarativeBase):  # 所有数据库模型都要继承这个基类
    pass


def get_db():  # 给 FastAPI 接口使用的数据库连接依赖
    db = SessionLocal()  # 创建一个数据库会话
    try:
        yield db  # 把数据库会话交给接口使用
    finally:
        db.close()  # 接口执行完后关闭数据库会话

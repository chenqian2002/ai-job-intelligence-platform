from pydantic_settings import BaseSettings, SettingsConfigDict  # 导入配置读取工具


class Settings(BaseSettings):  # 定义项目配置
    database_url: str = "postgresql+psycopg://job_user:job_password@localhost:5432/job_ai"  # 默认数据库地址
    llm_api_url: str = ""    # 中转站 API 地址
    llm_api_key: str = ""    # 中转站 API Key
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")  # 允许从 .env 文件读取配置


settings = Settings()  # 创建全局配置对象

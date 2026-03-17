from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Tourism Planner Backend"
    AMAP_API_KEY: str = "ea19763e23acf40a38a0432d4104b736"
    
    # LLM Settings
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.deepseek.com"
    LLM_MODEL_NAME: str = "deepseek-chat"
    
    # DB Settings
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "20260612"
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_DB: str = "ai_trip"
    
    @property
    def ASYNC_DATABASE_URL(self) -> str:
        return f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"

    # JWT Settings
    SECRET_KEY: str = "bc629657c94b6de84742e0d37e584f09d592b575a7f29f17"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 1 week

    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra fields in .env just in case

settings = Settings()

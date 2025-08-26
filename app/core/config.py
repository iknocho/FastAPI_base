from pydantic_settings import BaseSettings, SettingsConfigDict
import os

from urllib.parse import quote_plus


class Settings(BaseSettings):
    debug: bool = True
    enable_api_logging: bool = False
    
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str
    mysql_password: str
    mysql_database: str
    
    azure_openai_api_version: str = "2024-05-01-preview"
    azure_openai_endpoint: str = "https://openai-dev-eastus.openai.azure.com"
    azure_openai_api_key: str = "1234567890"
    azure_openai_deployment_name: str = "gpt-4o-1120"

    azure_search_endpoint: str = ""
    azure_search_index_name: str = "product-support-index"
    azure_search_index_name_crawlling: str = "product-support-index"
    azure_search_api_key: str = "1234567890"

    azure_translator_api_key: str = ""
    azure_translator_endpoint: str = ""
    azure_translator_region: str = ""

    azure_mysql_host: str = ""
    azure_mysql_user: str = ""
    azure_mysql_password: str = ""
    azure_mysql_db: str = ""    
    azure_mysql_port: int = 3306
    
    @property
    def database_url(self) -> str:
        encoded_password = quote_plus(self.azure_mysql_password)
        url = f"mysql+aiomysql://{self.azure_mysql_user}:{encoded_password}@{self.azure_mysql_host}:{self.azure_mysql_port}/{self.azure_mysql_db}"
        return url

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
        env_file=".env",  # 이 줄을 추가
        env_file_encoding="utf-8"  # 선택사항
    )


settings = Settings() 

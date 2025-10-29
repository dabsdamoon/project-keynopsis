"""
Configuration loader for Keynopsis MVP
Loads settings from .env file
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Application configuration"""

    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-4o-mini')
    LLM_MAX_TOKENS = int(os.getenv('LLM_MAX_TOKENS', '4000'))
    LLM_TEMPERATURE = float(os.getenv('LLM_TEMPERATURE', '0.3'))

    # Email (Gmail SMTP)
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER = os.getenv('SMTP_USER')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    SMTP_FROM_NAME = os.getenv('SMTP_FROM_NAME', 'Keynopsis Newsletter')

    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///data/keynopsis.db')

    # App Settings
    APP_NAME = os.getenv('APP_NAME', 'Keynopsis')
    APP_ENV = os.getenv('APP_ENV', 'development')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # Streamlit Auth
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'changeme123')

    # Collection Settings
    MAX_ARTICLES_PER_KEYWORD = int(os.getenv('MAX_ARTICLES_PER_KEYWORD', '50'))
    COLLECTION_DAYS_BACK = int(os.getenv('COLLECTION_DAYS_BACK', '7'))
    REQUEST_DELAY_SECONDS = float(os.getenv('REQUEST_DELAY_SECONDS', '2'))

    @classmethod
    def validate(cls):
        """Validate required settings"""
        errors = []

        if not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is not set")

        if not cls.SMTP_USER or not cls.SMTP_PASSWORD:
            errors.append("SMTP credentials are not set (SMTP_USER, SMTP_PASSWORD)")

        if errors:
            error_msg = "\n".join(errors)
            raise ValueError(f"Configuration errors:\n{error_msg}\n\nPlease check your .env file")

        return True

    @classmethod
    def get_data_dir(cls):
        """Get data directory path"""
        data_dir = Path(__file__).parent.parent.parent / 'data'
        data_dir.mkdir(exist_ok=True)
        return data_dir

    @classmethod
    def get_images_dir(cls):
        """Get images directory path"""
        images_dir = cls.get_data_dir() / 'images'
        images_dir.mkdir(exist_ok=True)
        return images_dir


def get_config():
    """Get configuration instance"""
    return Config


if __name__ == '__main__':
    # Test configuration
    config = Config()
    print("Configuration loaded:")
    print(f"  LLM Model: {config.LLM_MODEL}")
    print(f"  Database: {config.DATABASE_URL}")
    print(f"  App Name: {config.APP_NAME}")
    print(f"  Data Dir: {config.get_data_dir()}")

    try:
        config.validate()
        print("\n✅ Configuration is valid!")
    except ValueError as e:
        print(f"\n❌ Configuration error:\n{e}")

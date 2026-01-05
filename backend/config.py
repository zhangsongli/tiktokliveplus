"""
应用配置文件
集中管理所有配置项，支持环境变量覆盖
"""
import os
from datetime import timedelta

class Config:
    """基础配置类"""
    # 应用密钥
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'tiktok-live-streaming-secret-key-2024-change-this-in-production'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-tiktok-live-change-this-in-production'
    
    # JWT配置
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///tiktok_live.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 文件上传配置
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv'}
    ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'aac', 'm4a', 'flac'}
    ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'bmp'}
    
    # 推流配置
    STREAMING_CHECK_INTERVAL = 5  # 秒
    MAX_STREAMING_DURATION = 24 * 60 * 60  # 24小时
    RECONNECT_ATTEMPTS = 3
    RECONNECT_DELAY = 10  # 秒
    
    # 系统配置
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5
    
    # 安全配置
    BCRYPT_LOG_ROUNDS = 12
    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_LOCKOUT_DURATION = 15 * 60  # 15分钟
    
    # API配置
    API_RATE_LIMIT = "100 per hour"
    API_TIMEOUT = 30  # 秒
    
    # TikTok配置
    TIKTOK_API_BASE_URL = "https://www.tiktok.com/api"
    TIKTOK_LOGIN_TIMEOUT = 300  # 5分钟
    TIKTOK_STREAM_CHECK_INTERVAL = 30  # 秒

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or 'sqlite:///tiktok_live_dev.db'

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    LOG_LEVEL = 'INFO'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///tiktok_live_prod.db'

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# 配置映射
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """获取当前环境配置"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, DevelopmentConfig)()
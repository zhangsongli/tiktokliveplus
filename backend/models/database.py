"""
数据库模型定义
使用SQLAlchemy ORM管理数据库
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

def init_db(app):
    """初始化数据库"""
    db.init_app(app)
    with app.app_context():
        db.create_all()

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    tiktok_accounts = db.relationship('TikTokAccount', backref='user', lazy=True, cascade='all, delete-orphan')
    live_sessions = db.relationship('LiveSession', backref='user', lazy=True, cascade='all, delete-orphan')
    media_files = db.relationship('MediaFile', backref='user', lazy=True, cascade='all, delete-orphan')

class TikTokAccount(db.Model):
    """TikTok账号模型"""
    __tablename__ = 'tiktok_accounts'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    display_name = db.Column(db.String(100))
    cookies = db.Column(db.Text)  # JSON格式的cookies
    is_logged_in = db.Column(db.Boolean, default=False)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 账号状态
    status = db.Column(db.String(20), default='inactive')  # active, inactive, banned
    followers_count = db.Column(db.Integer, default=0)
    following_count = db.Column(db.Integer, default=0)
    
    # 关联关系
    live_sessions = db.relationship('LiveSession', backref='tiktok_account', lazy=True)

class LiveSession(db.Model):
    """直播会话模型"""
    __tablename__ = 'live_sessions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    tiktok_account_id = db.Column(db.String(36), db.ForeignKey('tiktok_accounts.id'))
    
    # 直播信息
    title = db.Column(db.String(200))
    stream_key = db.Column(db.String(200))
    rtmp_url = db.Column(db.String(500))
    status = db.Column(db.String(20), default='preparing')  # preparing, streaming, paused, ended, error
    
    # 统计数据
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    duration = db.Column(db.Integer, default=0)  # 秒
    viewer_count = db.Column(db.Integer, default=0)
    max_viewers = db.Column(db.Integer, default=0)
    likes_count = db.Column(db.Integer, default=0)
    comments_count = db.Column(db.Integer, default=0)
    shares_count = db.Column(db.Integer, default=0)
    
    # 设置
    auto_play = db.Column(db.Boolean, default=True)
    loop_play = db.Column(db.Boolean, default=True)
    enable_danmaku = db.Column(db.Boolean, default=True)
    enable_gift = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MediaFile(db.Model):
    """媒体文件模型"""
    __tablename__ = 'media_files'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    
    # 文件信息
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.BigInteger, default=0)
    file_type = db.Column(db.String(50))  # video, audio, image
    mime_type = db.Column(db.String(100))
    
    # 媒体信息
    duration = db.Column(db.Integer, default=0)  # 秒
    width = db.Column(db.Integer)
    height = db.Column(db.Integer)
    bitrate = db.Column(db.Integer)
    fps = db.Column(db.Float)
    
    # 商品绑定
    product_info = db.Column(db.Text)  # JSON格式的商品信息
    
    # 状态
    status = db.Column(db.String(20), default='active')  # active, deleted
    play_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PlayQueue(db.Model):
    """播放队列模型"""
    __tablename__ = 'play_queues'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    live_session_id = db.Column(db.String(36), db.ForeignKey('live_sessions.id'), nullable=False)
    media_file_id = db.Column(db.String(36), db.ForeignKey('media_files.id'), nullable=False)
    
    # 队列信息
    position = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='waiting')  # waiting, playing, played, skipped
    play_time = db.Column(db.DateTime)
    
    # 点播信息
    requested_by = db.Column(db.String(100))  # 点播用户
    request_message = db.Column(db.Text)  # 点播留言
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DanmakuMessage(db.Model):
    """弹幕消息模型"""
    __tablename__ = 'danmaku_messages'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    live_session_id = db.Column(db.String(36), db.ForeignKey('live_sessions.id'), nullable=False)
    
    # 弹幕信息
    username = db.Column(db.String(100))
    message = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='normal')  # normal, gift, follow, share
    
    # 礼物信息
    gift_name = db.Column(db.String(100))
    gift_count = db.Column(db.Integer, default=0)
    gift_value = db.Column(db.Float, default=0.0)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SystemLog(db.Model):
    """系统日志模型"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    
    # 日志信息
    level = db.Column(db.String(20), default='info')  # debug, info, warning, error, critical
    module = db.Column(db.String(50))  # auth, tiktok, streaming, system
    action = db.Column(db.String(100))
    message = db.Column(db.Text)
    details = db.Column(db.Text)  # JSON格式的详细信息
    
    # 客户端信息
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
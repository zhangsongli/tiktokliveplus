#!/usr/bin/env python3
"""
TikTok无人直播系统 - 后端主应用
基于Flask的RESTful API服务，支持多用户、多系统部署
"""
import os
import sys
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
import logging
from logging.handlers import RotatingFileHandler

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.database import init_db
from routes.auth import auth_bp
from routes.tiktok import tiktok_bp
from routes.streaming import streaming_bp
from routes.files import files_bp
from routes.system import system_bp
from services.streaming_service import StreamingService
from utils.logger import setup_logger

def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    
    # 基础配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'tiktok-live-streaming-secret-key-2024')
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-tiktok-live')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
    
    # 数据库配置
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL', 
        'sqlite:///tiktok_live.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 文件上传配置
    app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
    
    # 初始化扩展
    CORS(app, origins=['*'], supports_credentials=True)
    jwt = JWTManager(app)
    
    # 初始化数据库
    init_db(app)
    
    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(tiktok_bp, url_prefix='/api/tiktok')
    app.register_blueprint(streaming_bp, url_prefix='/api/streaming')
    app.register_blueprint(files_bp, url_prefix='/api/files')
    app.register_blueprint(system_bp, url_prefix='/api/system')
    
    # 创建上传目录
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # 设置日志
    setup_logger(app)
    
    @app.route('/')
    def index():
        """API根路径"""
        return jsonify({
            'message': 'TikTok无人直播系统 API服务',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'auth': '/api/auth',
                'tiktok': '/api/tiktok',
                'streaming': '/api/streaming',
                'files': '/api/files',
                'system': '/api/system'
            }
        })
    
    @app.route('/api/health')
    def health_check():
        """健康检查接口"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat()
        })
    
    @app.errorhandler(404)
    def not_found(error):
        """404错误处理"""
        return jsonify({'error': '接口不存在'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """500错误处理"""
        app.logger.error(f'服务器错误: {str(error)}')
        return jsonify({'error': '服务器内部错误'}), 500
    
    return app

if __name__ == '__main__':
    from datetime import datetime
    
    app = create_app()
    
    # 启动推流服务
    streaming_service = StreamingService()
    streaming_service.start()
    
    # 运行应用
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    app.logger.info(f'启动TikTok无人直播系统，端口: {port}')
    app.run(host='0.0.0.0', port=port, debug=debug)
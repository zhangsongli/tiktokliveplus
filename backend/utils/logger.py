"""
日志工具模块
提供系统日志记录功能
"""
import logging
import os
import json
from datetime import datetime
import logging.handlers
from models.database import db, SystemLog

def setup_logger(app):
    """设置应用日志"""
    # 创建日志目录
    log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # 配置日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 文件日志处理器
    file_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'app.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # 错误日志处理器
    error_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, 'error.log'),
        maxBytes=10*1024*1024,
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    # 控制台日志处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    
    # 配置应用日志
    app.logger.setLevel(logging.DEBUG)
    app.logger.addHandler(file_handler)
    app.logger.addHandler(error_handler)
    app.logger.addHandler(console_handler)
    
    return app.logger

def log_action(user_id, module, action, message, level='info', details=None):
    """
    记录系统操作日志
    
    Args:
        user_id: 用户ID
        module: 模块名称
        action: 操作名称
        message: 操作描述
        level: 日志级别 (info, warning, error, debug)
        details: 详细信息
    """
    try:
        # 创建数据库日志记录
        system_log = SystemLog(
            user_id=user_id,
            module=module,
            action=action,
            message=message,
            level=level,
            details=json.dumps(details) if details else None,
            ip_address=None,  # 可以从请求上下文中获取
            user_agent=None
        )
        
        db.session.add(system_log)
        db.session.commit()
        
    except Exception as e:
        # 如果数据库日志失败，记录到文件
        logging.error(f'数据库日志记录失败: {str(e)}')
        
    # 同时记录到文件日志
    logger = logging.getLogger(module)
    log_message = f'用户{user_id} - {action}: {message}'
    
    if level == 'error':
        logger.error(log_message)
    elif level == 'warning':
        logger.warning(log_message)
    elif level == 'debug':
        logger.debug(log_message)
    else:
        logger.info(log_message)

def get_system_logs(user_id=None, module=None, action=None, level=None, limit=100):
    """
    获取系统日志
    
    Args:
        user_id: 用户ID过滤
        module: 模块过滤
        action: 操作过滤
        level: 日志级别过滤
        limit: 返回记录数限制
        
    Returns:
        日志记录列表
    """
    query = SystemLog.query
    
    if user_id:
        query = query.filter_by(user_id=user_id)
    if module:
        query = query.filter_by(module=module)
    if action:
        query = query.filter_by(action=action)
    if level:
        query = query.filter_by(level=level)
        
    logs = query.order_by(SystemLog.created_at.desc()).limit(limit).all()
    
    return [{
        'id': log.id,
        'user_id': log.user_id,
        'module': log.module,
        'action': log.action,
        'message': log.message,
        'level': log.level,
        'details': json.loads(log.details) if log.details else None,
        'ip_address': log.ip_address,
        'user_agent': log.user_agent,
        'created_at': log.created_at.isoformat()
    } for log in logs]

def clear_old_logs(days=30):
    """
    清理旧日志
    
    Args:
        days: 保留天数
    """
    try:
        from datetime import timedelta
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = SystemLog.query.filter(
            SystemLog.created_at < cutoff_date
        ).delete()
        
        db.session.commit()
        
        logging.info(f'清理了 {deleted_count} 条旧日志记录')
        return deleted_count
        
    except Exception as e:
        logging.error(f'清理日志失败: {str(e)}')
        return 0
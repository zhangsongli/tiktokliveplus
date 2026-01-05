"""
系统管理API路由
包括系统日志、配置管理、系统状态监控等功能
"""
from flask import Blueprint, request, jsonify, session
from models.database import db, SystemLog, User
from datetime import datetime, timedelta
import psutil
import platform
import os

system_bp = Blueprint('system', __name__)

def log_action(user_id, module, action, message, level='info', details=None):
    """记录系统日志"""
    log = SystemLog(
        user_id=user_id,
        level=level,
        module=module,
        action=action,
        message=message,
        details=str(details) if details else None,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    db.session.add(log)
    db.session.commit()

def require_auth():
    """验证用户登录状态"""
    user_id = session.get('user_id')
    if not user_id:
        return None, jsonify({'error': '未登录'}), 401
    return user_id, None, None

def require_admin():
    """验证管理员权限"""
    user_id = session.get('user_id')
    if not user_id:
        return None, jsonify({'error': '未登录'}), 401
    
    user = User.query.get(user_id)
    if not user or not user.is_admin:
        return None, jsonify({'error': '需要管理员权限'}), 403
    
    return user_id, None, None

@system_bp.route('/logs', methods=['GET'])
def get_system_logs():
    """获取系统日志"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        level = request.args.get('level')
        module = request.args.get('module')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        search = request.args.get('search', '').strip()
        
        # 构建查询
        query = SystemLog.query.filter_by(user_id=user_id)
        
        if level:
            query = query.filter_by(level=level)
        
        if module:
            query = query.filter_by(module=module)
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date)
                query = query.filter(SystemLog.created_at >= start_dt)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_dt = datetime.fromisoformat(end_date)
                query = query.filter(SystemLog.created_at <= end_dt)
            except ValueError:
                pass
        
        if search:
            query = query.filter(SystemLog.message.contains(search))
        
        # 分页查询
        pagination = query.order_by(SystemLog.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        logs = []
        for log in pagination.items:
            logs.append({
                'id': log.id,
                'level': log.level,
                'module': log.module,
                'action': log.action,
                'message': log.message,
                'details': log.details,
                'created_at': log.created_at.isoformat()
            })
        
        return jsonify({
            'logs': logs,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': '获取系统日志失败'}), 500

@system_bp.route('/stats', methods=['GET'])
def get_system_stats():
    """获取系统统计信息"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取用户统计
        user = User.query.get(user_id)
        
        # 获取今日统计
        today = datetime.utcnow().date()
        today_start = datetime.combine(today, datetime.min.time())
        
        # 今日日志统计
        today_logs = SystemLog.query.filter(
            SystemLog.user_id == user_id,
            SystemLog.created_at >= today_start
        ).count()
        
        # 今日错误统计
        today_errors = SystemLog.query.filter(
            SystemLog.user_id == user_id,
            SystemLog.level == 'error',
            SystemLog.created_at >= today_start
        ).count()
        
        # 最近7天统计
        seven_days_ago = today_start - timedelta(days=7)
        
        # 7天日志趋势
        daily_stats = []
        for i in range(7):
            date = today_start - timedelta(days=i)
            next_date = date + timedelta(days=1)
            
            day_logs = SystemLog.query.filter(
                SystemLog.user_id == user_id,
                SystemLog.created_at >= date,
                SystemLog.created_at < next_date
            ).count()
            
            day_errors = SystemLog.query.filter(
                SystemLog.user_id == user_id,
                SystemLog.level == 'error',
                SystemLog.created_at >= date,
                SystemLog.created_at < next_date
            ).count()
            
            daily_stats.append({
                'date': date.strftime('%Y-%m-%d'),
                'total_logs': day_logs,
                'error_logs': day_errors
            })
        
        # 模块统计
        module_stats = db.session.query(
            SystemLog.module,
            db.func.count(SystemLog.id).label('count')
        ).filter(
            SystemLog.user_id == user_id,
            SystemLog.created_at >= seven_days_ago
        ).group_by(SystemLog.module).all()
        
        module_data = []
        for module, count in module_stats:
            module_data.append({
                'module': module,
                'count': count
            })
        
        return jsonify({
            'user_stats': {
                'username': user.username,
                'created_at': user.created_at.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None
            },
            'today_stats': {
                'total_logs': today_logs,
                'error_logs': today_errors
            },
            'daily_trend': list(reversed(daily_stats)),
            'module_stats': module_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': '获取系统统计失败'}), 500

@system_bp.route('/system-info', methods=['GET'])
def get_system_info():
    """获取系统信息"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取系统信息
        system_info = {
            'platform': platform.system(),
            'platform_version': platform.version(),
            'architecture': platform.architecture()[0],
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'hostname': platform.node()
        }
        
        # 获取CPU信息
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        cpu_info = {
            'usage_percent': cpu_percent,
            'core_count': cpu_count,
            'frequency_mhz': cpu_freq.current if cpu_freq else None
        }
        
        # 获取内存信息
        memory = psutil.virtual_memory()
        memory_info = {
            'total_gb': round(memory.total / (1024**3), 2),
            'available_gb': round(memory.available / (1024**3), 2),
            'used_gb': round(memory.used / (1024**3), 2),
            'usage_percent': memory.percent
        }
        
        # 获取磁盘信息
        disk = psutil.disk_usage('/')
        disk_info = {
            'total_gb': round(disk.total / (1024**3), 2),
            'free_gb': round(disk.free / (1024**3), 2),
            'used_gb': round(disk.used / (1024**3), 2),
            'usage_percent': round((disk.used / disk.total) * 100, 1)
        }
        
        # 获取网络信息
        net_io = psutil.net_io_counters()
        network_info = {
            'bytes_sent_gb': round(net_io.bytes_sent / (1024**3), 2),
            'bytes_recv_gb': round(net_io.bytes_recv / (1024**3), 2),
            'packets_sent': net_io.packets_sent,
            'packets_recv': net_io.packets_recv
        }
        
        # 获取进程信息
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                proc_info = proc.info
                if proc_info['cpu_percent'] > 0 or proc_info['memory_percent'] > 0.1:
                    processes.append({
                        'pid': proc_info['pid'],
                        'name': proc_info['name'],
                        'cpu_percent': proc_info['cpu_percent'],
                        'memory_percent': round(proc_info['memory_percent'], 2)
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # 按CPU使用率排序，取前10个
        processes = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:10]
        
        return jsonify({
            'system': system_info,
            'cpu': cpu_info,
            'memory': memory_info,
            'disk': disk_info,
            'network': network_info,
            'processes': processes,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': '获取系统信息失败'}), 500

@system_bp.route('/clear-logs', methods=['POST'])
def clear_logs():
    """清理系统日志"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        data = request.get_json()
        days_to_keep = data.get('days_to_keep', 30)
        
        if days_to_keep < 1:
            return jsonify({'error': '保留天数必须大于0'}), 400
        
        # 计算删除日期
        delete_date = datetime.utcnow() - timedelta(days=days_to_keep)
        
        # 删除旧日志
        deleted_count = SystemLog.query.filter(
            SystemLog.user_id == user_id,
            SystemLog.created_at < delete_date
        ).delete()
        
        db.session.commit()
        
        log_action(user_id, 'system', 'clear_logs', f'清理系统日志，保留{days_to_keep}天，删除{deleted_count}条记录')
        
        return jsonify({
            'message': '日志清理成功',
            'deleted_count': deleted_count,
            'days_to_keep': days_to_keep
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '清理日志失败'}), 500

@system_bp.route('/export-logs', methods=['GET'])
def export_logs():
    """导出系统日志"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取查询参数
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        format_type = request.args.get('format', 'json')
        
        # 构建查询
        query = SystemLog.query.filter_by(user_id=user_id)
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date)
                query = query.filter(SystemLog.created_at >= start_dt)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_dt = datetime.fromisoformat(end_date)
                query = query.filter(SystemLog.created_at <= end_dt)
            except ValueError:
                pass
        
        logs = query.order_by(SystemLog.created_at.desc()).all()
        
        if format_type == 'csv':
            # 生成CSV格式
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.writer(output)
            
            # 写入表头
            writer.writerow(['时间', '级别', '模块', '操作', '消息', '详情'])
            
            # 写入数据
            for log in logs:
                writer.writerow([
                    log.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    log.level,
                    log.module,
                    log.action,
                    log.message,
                    log.details or ''
                ])
            
            csv_content = output.getvalue()
            output.close()
            
            response = jsonify({
                'content': csv_content,
                'filename': f'system_logs_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.csv',
                'format': 'csv'
            })
            response.headers['Content-Type'] = 'application/json'
            return response
            
        else:
            # 生成JSON格式
            log_data = []
            for log in logs:
                log_data.append({
                    'timestamp': log.created_at.isoformat(),
                    'level': log.level,
                    'module': log.module,
                    'action': log.action,
                    'message': log.message,
                    'details': log.details
                })
            
            return jsonify({
                'logs': log_data,
                'filename': f'system_logs_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.json',
                'format': 'json'
            }), 200
        
    except Exception as e:
        return jsonify({'error': '导出日志失败'}), 500

@system_bp.route('/settings', methods=['GET'])
def get_settings():
    """获取系统设置"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 这里可以扩展为从数据库或配置文件读取设置
        # 目前返回默认设置
        settings = {
            'theme': 'light',
            'language': 'zh-CN',
            'timezone': 'Asia/Shanghai',
            'date_format': 'YYYY-MM-DD',
            'time_format': 'HH:mm:ss',
            'notifications': {
                'email': True,
                'push': True,
                'sms': False
            },
            'privacy': {
                'analytics': True,
                'crash_reports': True
            }
        }
        
        return jsonify(settings), 200
        
    except Exception as e:
        return jsonify({'error': '获取设置失败'}), 500

@system_bp.route('/settings', methods=['PUT'])
def update_settings():
    """更新系统设置"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        data = request.get_json()
        
        # 这里可以扩展为保存到数据库或配置文件
        # 目前只记录日志
        
        log_action(user_id, 'system', 'update_settings', '更新系统设置', details=data)
        
        return jsonify({
            'message': '设置更新成功',
            'settings': data
        }), 200
        
    except Exception as e:
        return jsonify({'error': '更新设置失败'}), 500
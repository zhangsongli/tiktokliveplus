"""
TikTok相关API路由
包括账号管理、推流码获取、直播控制等功能
"""
from flask import Blueprint, request, jsonify, session
from models.database import db, TikTokAccount, LiveSession, MediaFile, SystemLog
from datetime import datetime
import uuid
import requests
import json
from urllib.parse import urlparse, parse_qs

tiktok_bp = Blueprint('tiktok', __name__)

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

@tiktok_bp.route('/accounts', methods=['GET'])
def get_accounts():
    """获取用户的TikTok账号列表"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        accounts = TikTokAccount.query.filter_by(user_id=user_id, is_deleted=False).all()
        
        account_list = []
        for account in accounts:
            account_list.append({
                'id': account.id,
                'username': account.username,
                'display_name': account.display_name,
                'cookies': account.cookies,
                'is_logged_in': account.is_logged_in,
                'is_active': account.is_active,
                'status': account.status,
                'followers_count': account.followers_count,
                'following_count': account.following_count,
                'created_at': account.created_at.isoformat(),
                'updated_at': account.updated_at.isoformat()
            })
        
        return jsonify({
            'accounts': account_list,
            'total': len(account_list)
        }), 200
        
    except Exception as e:
        log_action(user_id, 'tiktok', 'get_accounts_error', f'获取账号列表失败: {str(e)}', 'error')
        return jsonify({'error': '获取账号列表失败'}), 500

@tiktok_bp.route('/accounts', methods=['POST'])
def add_account():
    """添加TikTok账号"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        data = request.get_json()
        
        username = data.get('username', '').strip()
        cookie_data = data.get('cookie_data', '').strip()
        
        if not username or not cookie_data:
            return jsonify({'error': '用户名和Cookie不能为空'}), 400
        
        # 验证Cookie格式
        try:
            cookie_dict = json.loads(cookie_data)
            if not isinstance(cookie_dict, dict):
                raise ValueError("Cookie必须是JSON对象格式")
            # 验证通过，cookie_data已经是有效的JSON格式
        except json.JSONDecodeError:
            return jsonify({'error': 'Cookie格式错误，必须是有效的JSON格式'}), 400
        
        # 检查账号是否已存在
        existing_account = TikTokAccount.query.filter_by(
            user_id=user_id, 
            username=username, 
            is_deleted=False
        ).first()
        
        if existing_account:
            return jsonify({'error': '该账号已存在'}), 400
        
        # 创建新账号
        account = TikTokAccount(
            user_id=user_id,
            username=username,
            cookies=cookie_data,
            is_active=True
        )
        db.session.add(account)
        db.session.commit()
        
        log_action(user_id, 'tiktok', 'add_account', f'添加TikTok账号: {username}')
        
        return jsonify({
            'message': '账号添加成功',
            'account': {
                'id': account.id,
                'username': account.username,
                'display_name': account.display_name,
                'is_active': account.is_active,
                'is_logged_in': account.is_logged_in,
                'status': account.status,
                'created_at': account.created_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'tiktok', 'add_account_error', f'添加账号失败: {str(e)}', 'error')
        return jsonify({'error': '添加账号失败'}), 500

@tiktok_bp.route('/accounts/<account_id>', methods=['PUT'])
def update_account(account_id):
    """更新TikTok账号信息"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        account = TikTokAccount.query.filter_by(
            id=account_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        data = request.get_json()
        
        # 更新Cookie数据
        if 'cookie_data' in data:
            cookie_data = data['cookie_data'].strip()
            if cookie_data:
                try:
                    cookie_dict = json.loads(cookie_data)
                    if not isinstance(cookie_dict, dict):
                        raise ValueError("Cookie必须是JSON对象格式")
                    account.cookies = cookie_data
                except json.JSONDecodeError:
                    return jsonify({'error': 'Cookie格式错误'}), 400
        
        # 更新状态
        if 'is_active' in data:
            account.is_active = bool(data['is_active'])
        
        account.updated_at = datetime.utcnow()
        db.session.commit()
        
        log_action(user_id, 'tiktok', 'update_account', f'更新TikTok账号: {account.username}')
        
        return jsonify({
            'message': '账号信息更新成功',
            'account': {
                'id': account.id,
                'username': account.username,
                'display_name': account.display_name,
                'is_active': account.is_active,
                'is_logged_in': account.is_logged_in,
                'status': account.status,
                'updated_at': account.updated_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'tiktok', 'update_account_error', f'更新账号失败: {str(e)}', 'error')
        return jsonify({'error': '更新账号失败'}), 500

@tiktok_bp.route('/accounts/<account_id>', methods=['DELETE'])
def delete_account(account_id):
    """删除TikTok账号"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        account = TikTokAccount.query.filter_by(
            id=account_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        # 软删除
        account.is_deleted = True
        account.updated_at = datetime.utcnow()
        db.session.commit()
        
        log_action(user_id, 'tiktok', 'delete_account', f'删除TikTok账号: {account.username}')
        
        return jsonify({'message': '账号删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'tiktok', 'delete_account_error', f'删除账号失败: {str(e)}', 'error')
        return jsonify({'error': '删除账号失败'}), 500

@tiktok_bp.route('/accounts/<account_id>/stream-key', methods=['POST'])
def get_stream_key(account_id):
    """获取推流码"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        account = TikTokAccount.query.filter_by(
            id=account_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        if not account.is_active:
            return jsonify({'error': '账号已被禁用'}), 403
        
        # 这里应该调用TikTok API获取推流码
        # 由于TikTok API的限制，这里返回模拟数据
        # 实际使用时需要集成真实的TikTok API
        
        stream_key = f"rtmp://live-push.tiktok.com/live/{uuid.uuid4().hex[:16]}"
        stream_url = stream_key
        
        log_action(user_id, 'tiktok', 'get_stream_key', f'获取推流码: {account.username}')
        
        return jsonify({
            'message': '推流码获取成功',
            'stream_key': stream_key,
            'stream_url': stream_url,
            'expires_at': (datetime.utcnow().replace(hour=23, minute=59, second=59)).isoformat()
        }), 200
        
    except Exception as e:
        log_action(user_id, 'tiktok', 'get_stream_key_error', f'获取推流码失败: {str(e)}', 'error')
        return jsonify({'error': '获取推流码失败'}), 500

@tiktok_bp.route('/accounts/<account_id>/start-live', methods=['POST'])
def start_live_stream(account_id):
    """开始直播"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        data = request.get_json()
        
        account = TikTokAccount.query.filter_by(
            id=account_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
        
        if not account.is_active:
            return jsonify({'error': '账号已被禁用'}), 403
        
        title = data.get('title', '').strip()
        media_file_id = data.get('media_file_id')
        
        if not title:
            return jsonify({'error': '直播标题不能为空'}), 400
        
        if not media_file_id:
            return jsonify({'error': '请选择媒体文件'}), 400
        
        # 检查媒体文件
        media_file = MediaFile.query.filter_by(
            id=media_file_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not media_file:
            return jsonify({'error': '媒体文件不存在'}), 404
        
        # 检查是否已有进行中的直播
        active_stream = LiveSession.query.filter_by(
            tiktok_account_id=account_id,
            status='active'
        ).first()
        
        if active_stream:
            return jsonify({'error': '该账号已有进行中的直播'}), 400
        
        # 获取推流码
        stream_key = f"rtmp://live-push.tiktok.com/live/{uuid.uuid4().hex[:16]}"
        
        # 创建直播记录
        live_stream = LiveSession(
            user_id=user_id,
            tiktok_account_id=account_id,
            title=title,
            stream_key=stream_key,
            media_file_id=media_file_id,
            status='active'
        )
        db.session.add(live_stream)
        db.session.commit()
        
        log_action(user_id, 'tiktok', 'start_live', f'开始直播: {title}', details={
            'account': account.username,
            'media_file': media_file.filename
        })
        
        return jsonify({
            'message': '直播开始成功',
            'stream': {
                'id': live_stream.id,
                'title': live_stream.title,
                'stream_key': live_stream.stream_key,
                'status': live_stream.status,
                'created_at': live_stream.created_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'tiktok', 'start_live_error', f'开始直播失败: {str(e)}', 'error')
        return jsonify({'error': '开始直播失败'}), 500

@tiktok_bp.route('/accounts/<account_id>/stop-live', methods=['POST'])
def stop_live_stream(account_id):
    """停止直播"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 查找进行中的直播
        live_stream = LiveSession.query.filter_by(
            tiktok_account_id=account_id,
            status='active'
        ).first()
        
        if not live_stream:
            return jsonify({'error': '没有进行中的直播'}), 404
        
        # 更新直播状态
        live_stream.status = 'ended'
        live_stream.end_time = datetime.utcnow()
        db.session.commit()
        
        log_action(user_id, 'tiktok', 'stop_live', f'停止直播: {live_stream.title}')
        
        return jsonify({
            'message': '直播已停止',
            'stream': {
                'id': live_stream.id,
                'title': live_stream.title,
                'status': live_stream.status,
                'duration': (live_stream.end_time - live_stream.created_at).total_seconds()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'tiktok', 'stop_live_error', f'停止直播失败: {str(e)}', 'error')
        return jsonify({'error': '停止直播失败'}), 500

@tiktok_bp.route('/live-streams', methods=['GET'])
def get_live_streams():
    """获取直播记录"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        status = request.args.get('status')
        account_id = request.args.get('account_id')
        
        # 构建查询
        query = LiveSession.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if account_id:
            query = query.filter_by(account_id=account_id)
        
        # 分页查询
        pagination = query.order_by(LiveStream.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        streams = []
        for stream in pagination.items:
            streams.append({
                'id': stream.id,
                'title': stream.title,
                'stream_key': stream.stream_key,
                'status': stream.status,
                'created_at': stream.created_at.isoformat(),
                'ended_at': stream.end_time.isoformat() if stream.end_time else None,
                'account': {
                    'id': stream.tiktok_account.id,
                    'username': stream.tiktok_account.username,
                    'nickname': stream.tiktok_account.display_name
                } if stream.tiktok_account else None,
                'media_file': {
                    'id': stream.media_file.id,
                    'filename': stream.media_file.filename,
                    'file_type': stream.media_file.file_type
                } if stream.media_file else None
            })
        
        return jsonify({
            'streams': streams,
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
        log_action(user_id, 'tiktok', 'get_streams_error', f'获取直播记录失败: {str(e)}', 'error')
        return jsonify({'error': '获取直播记录失败'}), 500
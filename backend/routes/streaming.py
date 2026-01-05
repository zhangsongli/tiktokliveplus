"""
直播推流API路由
包括推流控制、队列管理、弹幕监听等功能
"""
from flask import Blueprint, request, jsonify, session
from models.database import db, LiveStream, MediaFile, SystemLog
from services.streaming_service import StreamingService
from utils.logger import log_action
import json

streaming_bp = Blueprint('streaming', __name__)

@streaming_bp.route('/start', methods=['POST'])
def start_streaming():
    """开始推流"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        data = request.get_json()
        account_id = data.get('account_id')
        media_file_id = data.get('media_file_id')
        
        if not account_id or not media_file_id:
            return jsonify({'error': '缺少必要参数'}), 400
            
        # 获取TikTok账号和媒体文件
        from models.database import TikTokAccount
        account = TikTokAccount.query.filter_by(id=account_id, user_id=user_id).first()
        media_file = MediaFile.query.filter_by(id=media_file_id, user_id=user_id).first()
        
        if not account or not media_file:
            return jsonify({'error': '账号或媒体文件不存在'}), 404
            
        # 启动推流服务
        streaming_service = StreamingService()
        result = streaming_service.start_streaming(
            account_id=account_id,
            media_file_id=media_file_id,
            rtmp_url=account.rtmp_url,
            stream_key=account.stream_key
        )
        
        if result['success']:
            log_action(user_id, 'streaming', 'start_success', f'开始推流: {media_file.filename}')
            return jsonify({
                'message': '推流已启动',
                'stream_id': result['stream_id']
            }), 200
        else:
            log_action(user_id, 'streaming', 'start_failed', f'推流启动失败: {result["error"]}', 'error')
            return jsonify({'error': result['error']}), 500
            
    except Exception as e:
        log_action(user_id, 'streaming', 'start_error', f'推流启动异常: {str(e)}', 'error')
        return jsonify({'error': '推流启动失败'}), 500

@streaming_bp.route('/stop', methods=['POST'])
def stop_streaming():
    """停止推流"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        data = request.get_json()
        stream_id = data.get('stream_id')
        
        if not stream_id:
            return jsonify({'error': '缺少推流ID'}), 400
            
        # 停止推流服务
        streaming_service = StreamingService()
        result = streaming_service.stop_streaming(stream_id)
        
        if result['success']:
            log_action(user_id, 'streaming', 'stop_success', f'停止推流: {stream_id}')
            return jsonify({'message': '推流已停止'}), 200
        else:
            log_action(user_id, 'streaming', 'stop_failed', f'停止推流失败: {result["error"]}', 'error')
            return jsonify({'error': result['error']}), 500
            
    except Exception as e:
        log_action(user_id, 'streaming', 'stop_error', f'停止推流异常: {str(e)}', 'error')
        return jsonify({'error': '停止推流失败'}), 500

@streaming_bp.route('/status/<stream_id>', methods=['GET'])
def get_streaming_status(stream_id):
    """获取推流状态"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        # 获取推流状态
        streaming_service = StreamingService()
        status = streaming_service.get_streaming_status(stream_id)
        
        return jsonify(status), 200
        
    except Exception as e:
        return jsonify({'error': '获取推流状态失败'}), 500

@streaming_bp.route('/queue', methods=['GET'])
def get_streaming_queue():
    """获取推流队列"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        # 获取当前用户的推流队列
        streams = LiveStream.query.filter_by(user_id=user_id).order_by(LiveStream.created_at.desc()).limit(10).all()
        
        queue_data = []
        for stream in streams:
            queue_data.append({
                'id': stream.id,
                'account_name': stream.account.name if stream.account else '未知账号',
                'media_filename': stream.media_file.filename if stream.media_file else '未知文件',
                'status': stream.status,
                'start_time': stream.start_time.isoformat() if stream.start_time else None,
                'end_time': stream.end_time.isoformat() if stream.end_time else None,
                'duration': stream.duration,
                'viewers': stream.viewers,
                'created_at': stream.created_at.isoformat()
            })
            
        return jsonify({'queue': queue_data}), 200
        
    except Exception as e:
        log_action(user_id, 'streaming', 'get_queue_error', f'获取推流队列失败: {str(e)}', 'error')
        return jsonify({'error': '获取推流队列失败'}), 500

@streaming_bp.route('/danmaku/<account_id>', methods=['GET'])
def get_danmaku(account_id):
    """获取弹幕数据"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        # 获取账号的弹幕数据
        from models.database import TikTokAccount
        account = TikTokAccount.query.filter_by(id=account_id, user_id=user_id).first()
        
        if not account:
            return jsonify({'error': '账号不存在'}), 404
            
        # 获取弹幕数据（这里需要实现具体的弹幕监听逻辑）
        streaming_service = StreamingService()
        danmaku_data = streaming_service.get_danmaku_data(account_id)
        
        return jsonify({'danmaku': danmaku_data}), 200
        
    except Exception as e:
        log_action(user_id, 'streaming', 'get_danmaku_error', f'获取弹幕失败: {str(e)}', 'error')
        return jsonify({'error': '获取弹幕失败'}), 500

@streaming_bp.route('/smart-switch', methods=['POST'])
def smart_switch():
    """智能切换"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        data = request.get_json()
        account_id = data.get('account_id')
        trigger_type = data.get('trigger_type')  # 'danmaku', 'keyword', 'manual'
        trigger_data = data.get('trigger_data', {})
        
        if not account_id or not trigger_type:
            return jsonify({'error': '缺少必要参数'}), 400
            
        # 执行智能切换
        streaming_service = StreamingService()
        result = streaming_service.smart_switch(account_id, trigger_type, trigger_data)
        
        if result['success']:
            log_action(user_id, 'streaming', 'smart_switch_success', f'智能切换成功: {trigger_type}')
            return jsonify({'message': '智能切换成功'}), 200
        else:
            log_action(user_id, 'streaming', 'smart_switch_failed', f'智能切换失败: {result["error"]}', 'error')
            return jsonify({'error': result['error']}), 500
            
    except Exception as e:
        log_action(user_id, 'streaming', 'smart_switch_error', f'智能切换异常: {str(e)}', 'error')
        return jsonify({'error': '智能切换失败'}), 500
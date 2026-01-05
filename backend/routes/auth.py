"""
用户认证API路由
"""
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import db, User, SystemLog
from datetime import datetime
import uuid

auth_bp = Blueprint('auth', __name__)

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

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field}不能为空'}), 400
        
        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        
        # 验证用户名格式
        if len(username) < 3 or len(username) > 20:
            return jsonify({'error': '用户名长度必须在3-20个字符之间'}), 400
        
        # 验证邮箱格式
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return jsonify({'error': '邮箱格式不正确'}), 400
        
        # 验证密码强度
        if len(password) < 6:
            return jsonify({'error': '密码长度至少6位'}), 400
        
        # 检查用户名和邮箱是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': '邮箱已被注册'}), 400
        
        # 创建新用户
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        # 记录注册日志
        log_action(user.id, 'auth', 'register', f'用户 {username} 注册成功')
        
        return jsonify({
            'message': '注册成功',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'created_at': user.created_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_action(None, 'auth', 'register_error', f'注册失败: {str(e)}', 'error')
        return jsonify({'error': '注册失败，请稍后重试'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        
        username_or_email = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username_or_email or not password:
            return jsonify({'error': '用户名/邮箱和密码不能为空'}), 400
        
        # 查找用户（支持用户名或邮箱登录）
        user = User.query.filter(
            (User.username == username_or_email) | (User.email == username_or_email.lower())
        ).first()
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        if not user.is_active:
            return jsonify({'error': '账号已被禁用'}), 403
        
        # 验证密码
        if not check_password_hash(user.password_hash, password):
            log_action(user.id, 'auth', 'login_failed', '密码错误', 'warning')
            return jsonify({'error': '密码错误'}), 401
        
        # 更新最后登录时间
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        # 创建会话
        session['user_id'] = user.id
        session['username'] = user.username
        session['login_time'] = datetime.utcnow().isoformat()
        
        # 记录登录日志
        log_action(user.id, 'auth', 'login', f'用户 {user.username} 登录成功')
        
        return jsonify({
            'message': '登录成功',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'created_at': user.created_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        log_action(None, 'auth', 'login_error', f'登录失败: {str(e)}', 'error')
        return jsonify({'error': '登录失败，请稍后重试'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """用户登出"""
    try:
        user_id = session.get('user_id')
        if user_id:
            user = User.query.get(user_id)
            if user:
                log_action(user_id, 'auth', 'logout', f'用户 {user.username} 登出')
        
        # 清除会话
        session.clear()
        return jsonify({'message': '登出成功'}), 200
        
    except Exception as e:
        return jsonify({'error': '登出失败'}), 500

@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """获取用户信息"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        return jsonify({
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_active': user.is_active,
                'created_at': user.created_at.isoformat(),
                'updated_at': user.updated_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': '获取用户信息失败'}), 500

@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """更新用户信息"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        data = request.get_json()
        
        # 更新邮箱
        if 'email' in data:
            email = data['email'].strip().lower()
            if email != user.email:
                # 验证邮箱格式
                import re
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, email):
                    return jsonify({'error': '邮箱格式不正确'}), 400
                
                # 检查邮箱是否已被使用
                existing_user = User.query.filter_by(email=email).first()
                if existing_user and existing_user.id != user_id:
                    return jsonify({'error': '邮箱已被其他用户使用'}), 400
                
                user.email = email
        
        # 更新密码
        if 'password' in data:
            new_password = data['password']
            if len(new_password) < 6:
                return jsonify({'error': '密码长度至少6位'}), 400
            
            user.password_hash = generate_password_hash(new_password)
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        log_action(user_id, 'auth', 'update_profile', f'用户 {user.username} 更新个人信息')
        
        return jsonify({
            'message': '个人信息更新成功',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'updated_at': user.updated_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'auth', 'update_profile_error', f'更新个人信息失败: {str(e)}', 'error')
        return jsonify({'error': '更新个人信息失败'}), 500

@auth_bp.route('/check', methods=['GET'])
def check_auth():
    """检查登录状态"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'authenticated': False}), 200
        
        user = User.query.get(user_id)
        if not user or not user.is_active:
            session.clear()
            return jsonify({'authenticated': False}), 200
        
        return jsonify({
            'authenticated': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 200
        
    except Exception as e:
        return jsonify({'authenticated': False}), 200
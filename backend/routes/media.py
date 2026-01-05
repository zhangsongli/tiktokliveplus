"""
媒体文件管理API路由
包括文件上传、管理、商品绑定等功能
"""
from flask import Blueprint, request, jsonify, session, current_app
from models.database import db, MediaFile, Product, SystemLog
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import uuid
import mimetypes

media_bp = Blueprint('media', __name__)

# 允许的文件类型
ALLOWED_VIDEO_TYPES = {
    'mp4', 'avi', 'mov', 'wmv', 'flv', 'mkv', 'webm', 'm4v'
}
ALLOWED_AUDIO_TYPES = {
    'mp3', 'wav', 'flac', 'aac', 'm4a', 'ogg', 'wma'
}
ALLOWED_IMAGE_TYPES = {
    'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg'
}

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

def allowed_file(filename, allowed_types):
    """检查文件类型是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_types

def get_file_type(filename):
    """根据文件扩展名判断文件类型"""
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    if ext in ALLOWED_VIDEO_TYPES:
        return 'video'
    elif ext in ALLOWED_AUDIO_TYPES:
        return 'audio'
    elif ext in ALLOWED_IMAGE_TYPES:
        return 'image'
    else:
        return 'other'

def format_file_size(size_bytes):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

@media_bp.route('/upload', methods=['POST'])
def upload_file():
    """上传媒体文件"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '文件名为空'}), 400
        
        # 检查文件类型
        file_type = get_file_type(file.filename)
        if file_type == 'other':
            return jsonify({'error': '不支持的文件类型'}), 400
        
        # 生成安全的文件名
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        # 创建用户目录
        user_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
        os.makedirs(user_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(user_dir, unique_filename)
        file.save(file_path)
        
        # 获取文件大小
        file_size = os.path.getsize(file_path)
        
        # 创建媒体文件记录
        media_file = MediaFile(
            user_id=user_id,
            filename=filename,
            unique_filename=unique_filename,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            mime_type=mimetypes.guess_type(filename)[0] or 'application/octet-stream'
        )
        db.session.add(media_file)
        db.session.commit()
        
        log_action(user_id, 'media', 'upload', f'上传文件: {filename}', details={
            'file_type': file_type,
            'file_size': format_file_size(file_size)
        })
        
        return jsonify({
            'message': '文件上传成功',
            'file': {
                'id': media_file.id,
                'filename': media_file.filename,
                'file_type': media_file.file_type,
                'file_size': format_file_size(media_file.file_size),
                'created_at': media_file.created_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'media', 'upload_error', f'文件上传失败: {str(e)}', 'error')
        return jsonify({'error': '文件上传失败'}), 500

@media_bp.route('/files', methods=['GET'])
def get_files():
    """获取媒体文件列表"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        file_type = request.args.get('file_type')
        search = request.args.get('search', '').strip()
        
        # 构建查询
        query = MediaFile.query.filter_by(user_id=user_id, is_deleted=False)
        
        if file_type:
            query = query.filter_by(file_type=file_type)
        
        if search:
            query = query.filter(MediaFile.filename.contains(search))
        
        # 分页查询
        pagination = query.order_by(MediaFile.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        files = []
        for file in pagination.items:
            files.append({
                'id': file.id,
                'filename': file.filename,
                'file_type': file.file_type,
                'file_size': format_file_size(file.file_size),
                'duration': file.duration,
                'thumbnail_path': file.thumbnail_path,
                'created_at': file.created_at.isoformat(),
                'product_count': len(file.products)
            })
        
        return jsonify({
            'files': files,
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
        log_action(user_id, 'media', 'get_files_error', f'获取文件列表失败: {str(e)}', 'error')
        return jsonify({'error': '获取文件列表失败'}), 500

@media_bp.route('/files/<file_id>', methods=['GET'])
def get_file(file_id):
    """获取单个文件详情"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        file = MediaFile.query.filter_by(
            id=file_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not file:
            return jsonify({'error': '文件不存在'}), 404
        
        # 获取关联的商品
        products = []
        for product in file.products:
            products.append({
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'price': product.price,
                'image_url': product.image_url,
                'product_url': product.product_url
            })
        
        return jsonify({
            'file': {
                'id': file.id,
                'filename': file.filename,
                'file_type': file.file_type,
                'file_size': format_file_size(file.file_size),
                'duration': file.duration,
                'thumbnail_path': file.thumbnail_path,
                'created_at': file.created_at.isoformat(),
                'products': products
            }
        }), 200
        
    except Exception as e:
        log_action(user_id, 'media', 'get_file_error', f'获取文件详情失败: {str(e)}', 'error')
        return jsonify({'error': '获取文件详情失败'}), 500

@media_bp.route('/files/<file_id>', methods=['DELETE'])
def delete_file(file_id):
    """删除媒体文件"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        file = MediaFile.query.filter_by(
            id=file_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not file:
            return jsonify({'error': '文件不存在'}), 404
        
        # 软删除
        file.is_deleted = True
        file.updated_at = datetime.utcnow()
        db.session.commit()
        
        # 可选：物理删除文件
        # if os.path.exists(file.file_path):
        #     os.remove(file.file_path)
        
        log_action(user_id, 'media', 'delete_file', f'删除文件: {file.filename}')
        
        return jsonify({'message': '文件删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'media', 'delete_file_error', f'删除文件失败: {str(e)}', 'error')
        return jsonify({'error': '删除文件失败'}), 500

@media_bp.route('/files/<file_id>/products', methods=['POST'])
def bind_product(file_id):
    """绑定商品到媒体文件"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        file = MediaFile.query.filter_by(
            id=file_id, 
            user_id=user_id, 
            is_deleted=False
        ).first()
        
        if not file:
            return jsonify({'error': '文件不存在'}), 404
        
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['name', 'price', 'product_url']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field}不能为空'}), 400
        
        name = data['name'].strip()
        description = data.get('description', '').strip()
        price = float(data['price'])
        product_url = data['product_url'].strip()
        image_url = data.get('image_url', '').strip()
        
        # 验证价格
        if price <= 0:
            return jsonify({'error': '价格必须大于0'}), 400
        
        # 验证URL格式
        from urllib.parse import urlparse
        if not urlparse(product_url).scheme:
            return jsonify({'error': '商品链接格式不正确'}), 400
        
        # 创建商品
        product = Product(
            user_id=user_id,
            media_file_id=file_id,
            name=name,
            description=description,
            price=price,
            product_url=product_url,
            image_url=image_url
        )
        db.session.add(product)
        db.session.commit()
        
        log_action(user_id, 'media', 'bind_product', f'绑定商品: {name} -> {file.filename}', details={
            'price': price,
            'product_url': product_url
        })
        
        return jsonify({
            'message': '商品绑定成功',
            'product': {
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'product_url': product.product_url,
                'created_at': product.created_at.isoformat()
            }
        }), 201
        
    except ValueError as e:
        return jsonify({'error': '价格格式错误'}), 400
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'media', 'bind_product_error', f'绑定商品失败: {str(e)}', 'error')
        return jsonify({'error': '绑定商品失败'}), 500

@media_bp.route('/products/<product_id>', methods=['PUT'])
def update_product(product_id):
    """更新商品信息"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        product = Product.query.filter_by(
            id=product_id, 
            user_id=user_id
        ).first()
        
        if not product:
            return jsonify({'error': '商品不存在'}), 404
        
        data = request.get_json()
        
        # 更新字段
        if 'name' in data:
            product.name = data['name'].strip()
        
        if 'description' in data:
            product.description = data.get('description', '').strip()
        
        if 'price' in data:
            price = float(data['price'])
            if price <= 0:
                return jsonify({'error': '价格必须大于0'}), 400
            product.price = price
        
        if 'product_url' in data:
            product_url = data['product_url'].strip()
            from urllib.parse import urlparse
            if not urlparse(product_url).scheme:
                return jsonify({'error': '商品链接格式不正确'}), 400
            product.product_url = product_url
        
        if 'image_url' in data:
            product.image_url = data['image_url'].strip()
        
        product.updated_at = datetime.utcnow()
        db.session.commit()
        
        log_action(user_id, 'media', 'update_product', f'更新商品: {product.name}')
        
        return jsonify({
            'message': '商品信息更新成功',
            'product': {
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'updated_at': product.updated_at.isoformat()
            }
        }), 200
        
    except ValueError as e:
        return jsonify({'error': '价格格式错误'}), 400
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'media', 'update_product_error', f'更新商品失败: {str(e)}', 'error')
        return jsonify({'error': '更新商品失败'}), 500

@media_bp.route('/products/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    """删除商品"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        product = Product.query.filter_by(
            id=product_id, 
            user_id=user_id
        ).first()
        
        if not product:
            return jsonify({'error': '商品不存在'}), 404
        
        product_name = product.name
        db.session.delete(product)
        db.session.commit()
        
        log_action(user_id, 'media', 'delete_product', f'删除商品: {product_name}')
        
        return jsonify({'message': '商品删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        log_action(user_id, 'media', 'delete_product_error', f'删除商品失败: {str(e)}', 'error')
        return jsonify({'error': '删除商品失败'}), 500

@media_bp.route('/products', methods=['GET'])
def get_products():
    """获取商品列表"""
    user_id, error_response, error_code = require_auth()
    if error_response:
        return error_response, error_code
    
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        search = request.args.get('search', '').strip()
        
        # 构建查询
        query = Product.query.filter_by(user_id=user_id)
        
        if search:
            query = query.filter(Product.name.contains(search))
        
        # 分页查询
        pagination = query.order_by(Product.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        products = []
        for product in pagination.items:
            products.append({
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'price': product.price,
                'image_url': product.image_url,
                'product_url': product.product_url,
                'created_at': product.created_at.isoformat(),
                'media_file': {
                    'id': product.media_file.id,
                    'filename': product.media_file.filename
                } if product.media_file else None
            })
        
        return jsonify({
            'products': products,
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
        log_action(user_id, 'media', 'get_products_error', f'获取商品列表失败: {str(e)}', 'error')
        return jsonify({'error': '获取商品列表失败'}), 500
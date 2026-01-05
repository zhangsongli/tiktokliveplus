"""
文件管理API路由
包括文件上传、下载、删除等功能
"""
from flask import Blueprint, request, jsonify, session, current_app, send_file
from models.database import db, MediaFile, SystemLog
from werkzeug.utils import secure_filename
from utils.logger import log_action
import os
import uuid
import mimetypes

files_bp = Blueprint('files', __name__)

ALLOWED_EXTENSIONS = {
    'video': ['mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv', 'webm'],
    'audio': ['mp3', 'wav', 'aac', 'flac', 'm4a', 'ogg'],
    'image': ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']
}

def allowed_file(filename, file_type=None):
    """检查文件类型是否允许"""
    if '.' not in filename:
        return False
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    if file_type:
        return ext in ALLOWED_EXTENSIONS.get(file_type, [])
    
    for extensions in ALLOWED_EXTENSIONS.values():
        if ext in extensions:
            return True
    return False

def get_file_type(filename):
    """获取文件类型"""
    ext = filename.rsplit('.', 1)[1].lower()
    for file_type, extensions in ALLOWED_EXTENSIONS.items():
        if ext in extensions:
            return file_type
    return 'unknown'

@files_bp.route('/upload', methods=['POST'])
def upload_file():
    """上传文件"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        if 'file' not in request.files:
            return jsonify({'error': '没有上传文件'}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
            
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件格式'}), 400
            
        # 生成唯一文件名
        filename = secure_filename(file.filename)
        file_ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        
        # 保存文件
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # 获取文件信息
        file_size = os.path.getsize(file_path)
        file_type = get_file_type(filename)
        mime_type, _ = mimetypes.guess_type(filename)
        
        # 创建数据库记录
        media_file = MediaFile(
            user_id=user_id,
            filename=filename,
            unique_filename=unique_filename,
            file_path=file_path,
            file_size=file_size,
            file_type=file_type,
            mime_type=mime_type or 'application/octet-stream',
            duration=0,  # TODO: 获取视频时长
            status='active'
        )
        
        db.session.add(media_file)
        db.session.commit()
        
        log_action(user_id, 'files', 'upload_success', f'上传文件: {filename} ({file_size} bytes)')
        
        return jsonify({
            'message': '文件上传成功',
            'file': {
                'id': media_file.id,
                'filename': media_file.filename,
                'file_type': media_file.file_type,
                'file_size': media_file.file_size,
                'duration': media_file.duration,
                'created_at': media_file.created_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        log_action(user_id, 'files', 'upload_error', f'文件上传失败: {str(e)}', 'error')
        return jsonify({'error': '文件上传失败'}), 500

@files_bp.route('/list', methods=['GET'])
def list_files():
    """获取文件列表"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        file_type = request.args.get('type', 'all')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        
        # 构建查询
        query = MediaFile.query.filter_by(user_id=user_id, status='active')
        
        if file_type != 'all':
            query = query.filter_by(file_type=file_type)
            
        # 分页查询
        pagination = query.order_by(MediaFile.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        files_data = []
        for file in pagination.items:
            files_data.append({
                'id': file.id,
                'filename': file.filename,
                'file_type': file.file_type,
                'file_size': file.file_size,
                'duration': file.duration,
                'product_count': len(file.products),
                'created_at': file.created_at.isoformat(),
                'updated_at': file.updated_at.isoformat()
            })
            
        return jsonify({
            'files': files_data,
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
        log_action(user_id, 'files', 'list_error', f'获取文件列表失败: {str(e)}', 'error')
        return jsonify({'error': '获取文件列表失败'}), 500

@files_bp.route('/download/<int:file_id>', methods=['GET'])
def download_file(file_id):
    """下载文件"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        file_record = MediaFile.query.filter_by(id=file_id, user_id=user_id, status='active').first()
        
        if not file_record or not os.path.exists(file_record.file_path):
            return jsonify({'error': '文件不存在'}), 404
            
        log_action(user_id, 'files', 'download_success', f'下载文件: {file_record.filename}')
        
        return send_file(
            file_record.file_path,
            as_attachment=True,
            download_name=file_record.filename,
            mimetype=file_record.mime_type
        )
        
    except Exception as e:
        log_action(user_id, 'files', 'download_error', f'文件下载失败: {str(e)}', 'error')
        return jsonify({'error': '文件下载失败'}), 500

@files_bp.route('/delete/<int:file_id>', methods=['DELETE'])
def delete_file(file_id):
    """删除文件"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        file_record = MediaFile.query.filter_by(id=file_id, user_id=user_id).first()
        
        if not file_record:
            return jsonify({'error': '文件不存在'}), 404
            
        # 删除物理文件
        if os.path.exists(file_record.file_path):
            os.remove(file_record.file_path)
            
        # 删除数据库记录
        db.session.delete(file_record)
        db.session.commit()
        
        log_action(user_id, 'files', 'delete_success', f'删除文件: {file_record.filename}')
        
        return jsonify({'message': '文件删除成功'}), 200
        
    except Exception as e:
        log_action(user_id, 'files', 'delete_error', f'文件删除失败: {str(e)}', 'error')
        return jsonify({'error': '文件删除失败'}), 500

@files_bp.route('/info/<int:file_id>', methods=['GET'])
def get_file_info(file_id):
    """获取文件详细信息"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': '未登录'}), 401
            
        file_record = MediaFile.query.filter_by(id=file_id, user_id=user_id).first()
        
        if not file_record:
            return jsonify({'error': '文件不存在'}), 404
            
        # 获取关联的商品
        products = []
        for product in file_record.products:
            products.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'description': product.description,
                'url': product.url
            })
            
        return jsonify({
            'file': {
                'id': file_record.id,
                'filename': file_record.filename,
                'file_type': file_record.file_type,
                'file_size': file_record.file_size,
                'duration': file_record.duration,
                'status': file_record.status,
                'created_at': file_record.created_at.isoformat(),
                'updated_at': file_record.updated_at.isoformat(),
                'products': products
            }
        }), 200
        
    except Exception as e:
        log_action(user_id, 'files', 'get_info_error', f'获取文件信息失败: {str(e)}', 'error')
        return jsonify({'error': '获取文件信息失败'}), 500
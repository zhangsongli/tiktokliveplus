#!/usr/bin/env python3
"""
数据库初始化脚本
创建默认用户和必要的初始数据
"""
import os
import sys
from werkzeug.security import generate_password_hash

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models.database import db, User

def init_database():
    """初始化数据库"""
    app = create_app()
    
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 检查是否已存在默认用户
        admin_user = User.query.filter_by(username='admin').first()
        
        if not admin_user:
            # 创建默认管理员用户
            admin_user = User(
                username='admin',
                email='admin@example.com',
                password_hash=generate_password_hash('123456'),
                is_active=True
            )
            db.session.add(admin_user)
            
            # 创建测试用户
            test_user = User(
                username='test',
                email='test@example.com',
                password_hash=generate_password_hash('123456'),
                is_active=True
            )
            db.session.add(test_user)
            
            db.session.commit()
            print("✅ 默认用户创建成功")
            print("管理员账号: admin / 123456")
            print("测试账号: test / 123456")
        else:
            print("ℹ️  默认用户已存在")
        
        print("✅ 数据库初始化完成")

if __name__ == '__main__':
    init_database()
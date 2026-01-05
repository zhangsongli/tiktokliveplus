#!/usr/bin/env python3
"""
TikTok无人直播系统 - 启动脚本
提供命令行参数支持和环境配置
"""
import os
import sys
import argparse
import signal
from app import create_app
from services.streaming_service import StreamingService

def signal_handler(sig, frame):
    """信号处理函数"""
    print('\n正在关闭服务...')
    if streaming_service:
        streaming_service.stop()
    sys.exit(0)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='TikTok无人直播系统')
    parser.add_argument('--port', '-p', type=int, default=5000, help='服务端口 (默认: 5000)')
    parser.add_argument('--host', '-H', default='0.0.0.0', help='绑定地址 (默认: 0.0.0.0)')
    parser.add_argument('--debug', '-d', action='store_true', help='调试模式')
    parser.add_argument('--env', '-e', choices=['development', 'production', 'testing'], 
                       default='development', help='运行环境')
    
    args = parser.parse_args()
    
    # 设置环境变量
    os.environ['FLASK_ENV'] = args.env
    if args.debug:
        os.environ['FLASK_DEBUG'] = '1'
    
    # 创建应用
    app = create_app()
    
    # 启动推流服务
    global streaming_service
    streaming_service = StreamingService()
    streaming_service.start()
    
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 打印启动信息
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    TikTok无人直播系统                        ║
║                                                              ║
║  版本: 1.0.0                                                 ║
║  环境: {args.env:<12}                                          ║
║  地址: http://{args.host}:{args.port}                        ║
║                                                              ║
║  API端点:                                                    ║
║  - 认证: http://{args.host}:{args.port}/api/auth             ║
║  - TikTok: http://{args.host}:{args.port}/api/tiktok         ║
║  - 推流: http://{args.host}:{args.port}/api/streaming        ║
║  - 文件: http://{args.host}:{args.port}/api/files            ║
║  - 系统: http://{args.host}:{args.port}/api/system           ║
║                                                              ║
║  按 Ctrl+C 停止服务                                          ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # 运行应用
        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug,
            use_reloader=False  # 禁用重载器以避免重复启动推流服务
        )
    except KeyboardInterrupt:
        signal_handler(signal.SIGINT, None)
    finally:
        if streaming_service:
            streaming_service.stop()

if __name__ == '__main__':
    main()
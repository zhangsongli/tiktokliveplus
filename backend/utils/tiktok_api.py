"""
TikTok API客户端
处理TikTok相关的API调用，包括登录、获取推流码、直播间管理等
"""
import requests
import json
import time
import re
from datetime import datetime
from urllib.parse import urlencode, urlparse, parse_qs

class TikTokAPIClient:
    """TikTok API客户端"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.tiktok.com/'
        })
        
    def login_with_qr(self):
        """
        获取二维码登录信息
        Returns:
            dict: 包含二维码URL和扫码状态检查参数
        """
        try:
            # 获取二维码
            qr_url = "https://www.tiktok.com/api/qrcode/generate/"
            response = self.session.get(qr_url)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status_code') == 0:
                    return {
                        'success': True,
                        'qr_code_url': data.get('data', {}).get('qrcode_url'),
                        'token': data.get('data', {}).get('token'),
                        'check_url': data.get('data', {}).get('check_url')
                    }
            
            return {
                'success': False,
                'error': '获取二维码失败'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'二维码获取异常: {str(e)}'
            }
    
    def check_login_status(self, token):
        """
        检查登录状态
        
        Args:
            token: 扫码token
            
        Returns:
            dict: 登录状态信息
        """
        try:
            check_url = f"https://www.tiktok.com/api/qrcode/check/?token={token}"
            response = self.session.get(check_url)
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('status')
                
                if status == 'confirmed':
                    # 登录成功，获取cookies
                    cookies = self.session.cookies.get_dict()
                    return {
                        'success': True,
                        'status': 'confirmed',
                        'cookies': cookies,
                        'user_info': data.get('user_info', {})
                    }
                elif status == 'expired':
                    return {
                        'success': False,
                        'status': 'expired',
                        'error': '二维码已过期'
                    }
                elif status == 'waiting':
                    return {
                        'success': True,
                        'status': 'waiting',
                        'message': '等待扫码'
                    }
                else:
                    return {
                        'success': False,
                        'status': status,
                        'error': '未知状态'
                    }
            
            return {
                'success': False,
                'error': '检查登录状态失败'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'检查登录状态异常: {str(e)}'
            }
    
    def get_stream_key(self, cookies):
        """
        获取推流码
        
        Args:
            cookies: TikTok登录cookies
            
        Returns:
            dict: 推流码信息
        """
        try:
            # 设置cookies
            for name, value in cookies.items():
                self.session.cookies.set(name, value)
            
            # 获取直播间信息
            live_url = "https://www.tiktok.com/api/live/room/info/"
            response = self.session.get(live_url)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status_code') == 0:
                    room_info = data.get('data', {})
                    stream_key = room_info.get('stream_key')
                    rtmp_url = room_info.get('rtmp_url')
                    room_id = room_info.get('room_id')
                    
                    if stream_key and rtmp_url:
                        return {
                            'success': True,
                            'stream_key': stream_key,
                            'rtmp_url': rtmp_url,
                            'room_id': room_id,
                            'server_url': f"{rtmp_url}/{stream_key}"
                        }
            
            # 如果没有直播间，尝试创建
            create_url = "https://www.tiktok.com/api/live/room/create/"
            response = self.session.post(create_url, json={
                'title': 'TikTok Live Stream',
                'privacy': 'public'
            })
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status_code') == 0:
                    room_info = data.get('data', {})
                    return {
                        'success': True,
                        'stream_key': room_info.get('stream_key'),
                        'rtmp_url': room_info.get('rtmp_url'),
                        'room_id': room_info.get('room_id'),
                        'server_url': f"{room_info.get('rtmp_url')}/{room_info.get('stream_key')}"
                    }
            
            return {
                'success': False,
                'error': '获取推流码失败'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'获取推流码异常: {str(e)}'
            }
    
    def get_live_comments(self, room_id, cookies):
        """
        获取直播间弹幕
        
        Args:
            room_id: 直播间ID
            cookies: TikTok登录cookies
            
        Returns:
            dict: 弹幕列表
        """
        try:
            # 设置cookies
            for name, value in cookies.items():
                self.session.cookies.set(name, value)
            
            comments_url = f"https://www.tiktok.com/api/live/room/{room_id}/comments/"
            response = self.session.get(comments_url)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status_code') == 0:
                    comments = data.get('data', {}).get('comments', [])
                    return {
                        'success': True,
                        'comments': comments
                    }
            
            return {
                'success': False,
                'error': '获取弹幕失败'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'获取弹幕异常: {str(e)}'
            }
    
    def send_live_comment(self, room_id, message, cookies):
        """
        发送直播间弹幕
        
        Args:
            room_id: 直播间ID
            message: 弹幕内容
            cookies: TikTok登录cookies
            
        Returns:
            dict: 发送结果
        """
        try:
            # 设置cookies
            for name, value in cookies.items():
                self.session.cookies.set(name, value)
            
            send_url = f"https://www.tiktok.com/api/live/room/{room_id}/comment/send/"
            response = self.session.post(send_url, json={
                'message': message,
                'room_id': room_id
            })
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status_code') == 0:
                    return {
                        'success': True,
                        'message': '弹幕发送成功'
                    }
                else:
                    return {
                        'success': False,
                        'error': data.get('message', '弹幕发送失败')
                    }
            
            return {
                'success': False,
                'error': '弹幕发送请求失败'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'弹幕发送异常: {str(e)}'
            }

# 全局API客户端实例
tiktok_api = TikTokAPIClient()
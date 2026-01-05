"""
直播推流服务
负责实际的直播推流逻辑，包括队列管理、智能切换、弹幕监听等
"""
import threading
import time
import subprocess
import json
import requests
from datetime import datetime
from models.database import db, LiveSession, MediaFile, SystemLog
from utils.logger import log_action
from utils.tiktok_api import TikTokAPIClient as TikTokAPI
import os
import signal

class StreamingService:
    """直播推流服务"""
    
    def __init__(self):
        self.is_running = False
        self.current_stream = None
        self.stream_queue = []
        self.stream_thread = None
        self.ffmpeg_process = None
        self.tiktok_api = TikTokAPI()
        self.smart_switch_enabled = True
        self.bullet_screen_enabled = True
        self.current_position = 0
        
    def start(self):
        """启动推流服务"""
        if self.is_running:
            return
            
        self.is_running = True
        self.stream_thread = threading.Thread(target=self._stream_loop)
        self.stream_thread.daemon = True
        self.stream_thread.start()
        
        # 延迟记录日志，确保应用上下文可用
        def delayed_log():
            time.sleep(1)
            try:
                log_action(None, 'streaming', 'service_started', '推流服务已启动')
            except:
                pass  # 如果日志记录失败，忽略错误
                
        threading.Thread(target=delayed_log, daemon=True).start()
        
    def stop(self):
        """停止推流服务"""
        self.is_running = False
        
        # 停止当前推流
        if self.ffmpeg_process:
            self.ffmpeg_process.terminate()
            self.ffmpeg_process.wait()
            self.ffmpeg_process = None
            
        if self.stream_thread:
            self.stream_thread.join(timeout=5)
            
        # 延迟记录日志，确保应用上下文可用
        def delayed_log():
            time.sleep(1)
            try:
                log_action(None, 'streaming', 'service_stopped', '推流服务已停止')
            except:
                pass  # 如果日志记录失败，忽略错误
                
        threading.Thread(target=delayed_log, daemon=True).start()
        
    def add_to_queue(self, media_file_id, user_id, stream_key, server_url):
        """添加媒体文件到推流队列"""
        try:
            media_file = MediaFile.query.get(media_file_id)
            if not media_file:
                return False, '媒体文件不存在'
                
            stream_data = {
                'media_file_id': media_file_id,
                'user_id': user_id,
                'stream_key': stream_key,
                'server_url': server_url,
                'media_file': media_file,
                'status': 'queued',
                'created_at': datetime.now()
            }
            
            self.stream_queue.append(stream_data)
            
            # 延迟记录日志，确保应用上下文可用
            def delayed_log():
                try:
                    log_action(user_id, 'streaming', 'queue_added', f'添加文件到队列: {media_file.filename}')
                except:
                    pass
                    
            threading.Thread(target=delayed_log, daemon=True).start()
            return True, '已添加到推流队列'
            
        except Exception as e:
            def delayed_error_log():
                try:
                    log_action(user_id, 'streaming', 'queue_error', f'添加队列失败: {str(e)}', 'error')
                except:
                    pass
                    
            threading.Thread(target=delayed_error_log, daemon=True).start()
            return False, '添加队列失败'
            
    def remove_from_queue(self, index):
        """从队列中移除"""
        if 0 <= index < len(self.stream_queue):
            removed_item = self.stream_queue.pop(index)
            def delayed_log():
                try:
                    log_action(removed_item['user_id'], 'streaming', 'queue_removed', 
                              f'从队列移除: {removed_item["media_file"].filename}')
                except:
                    pass
                    
            threading.Thread(target=delayed_log, daemon=True).start()
            return True
        return False
        
    def get_queue_status(self):
        """获取队列状态"""
        queue_info = []
        for i, item in enumerate(self.stream_queue):
            queue_info.append({
                'index': i,
                'filename': item['media_file'].filename,
                'file_type': item['media_file'].file_type,
                'status': item['status'],
                'created_at': item['created_at'].isoformat()
            })
            
        return {
            'queue': queue_info,
            'current_stream': self._get_current_stream_info(),
            'is_running': self.is_running
        }
        
    def _get_current_stream_info(self):
        """获取当前推流信息"""
        if not self.current_stream:
            return None
            
        return {
            'filename': self.current_stream['media_file'].filename,
            'file_type': self.current_stream['media_file'].file_type,
            'start_time': self.current_stream.get('start_time', '').isoformat(),
            'duration': self.current_stream.get('duration', 0),
            'position': self.current_position
        }
        
    def _stream_loop(self):
        """推流主循环"""
        while self.is_running:
            try:
                if not self.stream_queue:
                    time.sleep(1)
                    continue
                    
                # 获取下一个推流任务
                self.current_stream = self.stream_queue.pop(0)
                self._start_streaming()
                
            except Exception as e:
                def delayed_error_log():
                    try:
                        log_action(None, 'streaming', 'stream_error', f'推流循环异常: {str(e)}', 'error')
                    except:
                        pass
                        
                threading.Thread(target=delayed_error_log, daemon=True).start()
                time.sleep(5)
                
    def _start_streaming(self):
        """开始推流"""
        try:
            stream_data = self.current_stream
            media_file = stream_data['media_file']
            user_id = stream_data['user_id']
            
            # 创建直播记录
            live_session = LiveSession(
                user_id=user_id,
                tiktok_account_id=None,  # TODO: 关联TikTok账号
                title=f"直播: {media_file.filename}",
                stream_key=stream_data['stream_key'],
                rtmp_url=stream_data['server_url'],
                status='streaming',
                start_time=datetime.now()
            )
            db.session.add(live_session)
            db.session.commit()
            
            stream_data['live_session_id'] = live_session.id
            stream_data['start_time'] = datetime.now()
            
            def delayed_log():
                try:
                    log_action(user_id, 'streaming', 'stream_started', f'开始推流: {media_file.filename}')
                except:
                    pass
                    
            threading.Thread(target=delayed_log, daemon=True).start()
            
            # 构建FFmpeg命令
            ffmpeg_cmd = self._build_ffmpeg_command(
                media_file.file_path,
                stream_data['server_url'],
                stream_data['stream_key']
            )
            
            # 启动FFmpeg进程
            self.ffmpeg_process = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid
            )
            
            # 监控推流状态
            self._monitor_streaming(live_session)
            
        except Exception as e:
            def delayed_error_log():
                try:
                    log_action(user_id, 'streaming', 'stream_start_error', f'推流启动失败: {str(e)}', 'error')
                except:
                    pass
                    
            threading.Thread(target=delayed_error_log, daemon=True).start()
            self._stop_current_stream()
            
    def _build_ffmpeg_command(self, input_file, server_url, stream_key):
        """构建FFmpeg推流命令"""
        rtmp_url = f"{server_url}/{stream_key}"
        
        # 基础推流命令
        cmd = [
            'ffmpeg',
            '-re',  # 按原始帧率读取
            '-i', input_file,  # 输入文件
            '-c:v', 'libx264',  # 视频编码
            '-c:a', 'aac',  # 音频编码
            '-strict', 'experimental',
            '-f', 'flv',  # 输出格式
            '-preset', 'veryfast',  # 编码预设
            '-tune', 'zerolatency',  # 低延迟优化
            '-bufsize', '3000k',  # 缓冲区大小
            '-maxrate', '3000k',  # 最大码率
            '-b:v', '2500k',  # 视频码率
            '-b:a', '128k',  # 音频码率
            '-ar', '44100',  # 音频采样率
            '-ac', '2',  # 音频声道
            rtmp_url
        ]
        
        return cmd
        
    def _monitor_streaming(self, live_stream):
        """监控推流状态"""
        try:
            while self.ffmpeg_process and self.ffmpeg_process.poll() is None:
                # 检查是否需要智能切换
                if self.smart_switch_enabled and self._check_smart_switch():
                    break
                    
                # 检查弹幕触发切换
                if self.bullet_screen_enabled and self._check_bullet_screen():
                    break
                    
                # 更新推流位置
                self.current_position += 1
                time.sleep(1)
                
            # 推流结束处理
            self._handle_stream_end(live_stream)
            
        except Exception as e:
            def delayed_error_log():
                try:
                    log_action(live_stream.user_id, 'streaming', 'monitor_error', f'监控异常: {str(e)}', 'error')
                except:
                    pass
                    
            threading.Thread(target=delayed_error_log, daemon=True).start()
            
    def _check_smart_switch(self):
        """检查智能切换条件"""
        # TODO: 实现智能切换逻辑
        # 例如：根据观看人数、互动率、时间段等条件
        return False
        
    def _check_bullet_screen(self):
        """检查弹幕触发切换"""
        # TODO: 实现弹幕监听和触发逻辑
        return False
        
    def _handle_stream_end(self, live_stream):
        """处理推流结束"""
        try:
            duration = (datetime.now() - live_stream.start_time).total_seconds()
            
            live_stream.status = 'completed'
            live_stream.end_time = datetime.now()
            live_stream.duration = int(duration)
            db.session.commit()
            
            def delayed_log():
                try:
                    log_action(live_stream.user_id, 'streaming', 'stream_ended', 
                              f'推流结束: {live_stream.media_file.filename} (时长: {int(duration)}秒)')
                except:
                    pass
                    
            threading.Thread(target=delayed_log, daemon=True).start()
                      
        except Exception as e:
            def delayed_error_log():
                try:
                    log_action(live_stream.user_id, 'streaming', 'stream_end_error', f'推流结束处理失败: {str(e)}', 'error')
                except:
                    pass
                    
            threading.Thread(target=delayed_error_log, daemon=True).start()
            
    def _stop_current_stream(self):
        """停止当前推流"""
        if self.ffmpeg_process:
            try:
                # 终止FFmpeg进程
                os.killpg(os.getpgid(self.ffmpeg_process.pid), signal.SIGTERM)
                self.ffmpeg_process.wait(timeout=5)
            except:
                try:
                    os.killpg(os.getpgid(self.ffmpeg_process.pid), signal.SIGKILL)
                except:
                    pass
                    
            self.ffmpeg_process = None
            
        self.current_stream = None
        self.current_position = 0
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站字幕提取工具
基于bili-subtitle-diarization技能
"""

import requests
import json
import os
import sys
import subprocess
import tempfile
import re
from pathlib import Path

def get_video_info(bvid: str) -> Dict:
    """获取视频信息，包括aid和cid"""
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": f"https://www.bilibili.com/video/{bvid}"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0:
            return data["data"]
        else:
            print(f"获取视频信息失败: {data.get('message')}")
            return {}
    except Exception as e:
        print(f"获取视频信息时出错: {e}")
        return {}

def get_bilibili_subtitle(bvid: str, cid: int) -> Optional[str]:
    """尝试从B站API获取字幕"""
    url = "https://api.bilibili.com/x/player/v2"
    params = {
        "cid": cid,
        "bvid": bvid,
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": f"https://www.bilibili.com/video/{bvid}"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0:
            subtitles = data["data"].get("subtitle", {}).get("subtitles", [])
            if subtitles:
                # 获取第一条字幕（通常是中文）
                subtitle_url = subtitles[0]["subtitle_url"]
                if not subtitle_url.startswith("http"):
                    subtitle_url = "https:" + subtitle_url
                
                subtitle_resp = requests.get(subtitle_url, timeout=10)
                subtitle_resp.raise_for_status()
                subtitle_data = subtitle_resp.json()
                
                # 转换为SRT格式
                srt_content = convert_json_to_srt(subtitle_data)
                return srt_content
            else:
                print("视频没有字幕")
                return None
        else:
            print(f"获取字幕API错误: {data.get('message')}")
            return None
    except Exception as e:
        print(f"获取B站字幕时出错: {e}")
        return None

def convert_json_to_srt(subtitle_json: dict) -> str:
    """将B站字幕JSON转换为SRT格式"""
    srt_lines = []
    body = subtitle_json.get("body", [])
    
    for i, item in enumerate(body, 1):
        start_time = format_timestamp(item["from"])
        end_time = format_timestamp(item["to"])
        content = item["content"]
        
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_time} --> {end_time}")
        srt_lines.append(f"{content}")
        srt_lines.append("")  # 空行分隔
    
    return "\n".join(srt_lines)

def format_timestamp(seconds: float) -> str:
    """将秒数转换为SRT时间戳格式"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millisecs = int((seconds % 1) * 1000)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

def download_audio_with_ytdlp(video_url: str, output_path: str) -> bool:
    """使用yt-dlp下载音频"""
    try:
        cmd = [
            "yt-dlp",
            "-f", "bestaudio[ext=m4a]/bestaudio/best",
            "--extract-audio",
            "--audio-format", "mp3",
            "--audio-quality", "0",
            "-o", output_path,
            video_url
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("音频下载成功")
            return True
        else:
            print(f"音频下载失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"下载音频时出错: {e}")
        return False

def transcribe_with_whisper(audio_path: str, output_srt_path: str) -> bool:
    """使用faster-whisper进行语音识别"""
    try:
        # 检查是否安装了faster-whisper
        import importlib
        spec = importlib.util.find_spec("faster_whisper")
        if spec is None:
            print("未安装faster-whisper，尝试安装...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "faster-whisper"])
        
        from faster_whisper import WhisperModel
        
        print("加载Whisper模型...")
        model = WhisperModel("base", device="cpu", compute_type="int8")
        
        print("开始语音识别...")
        segments, info = model.transcribe(
            audio_path,
            language="zh",
            beam_size=5,
            vad_filter=True,
            word_timestamps=True,
        )
        
        print(f"检测到语言: {info.language}, 概率: {info.language_probability}")
        
        # 写入SRT文件
        with open(output_srt_path, "w", encoding="utf-8") as f:
            for i, segment in enumerate(segments, 1):
                start = format_timestamp(segment.start)
                end = format_timestamp(segment.end)
                text = segment.text.strip()
                f.write(f"{i}\n{start} --> {end}\n{text}\n\n")
        
        print(f"转录完成，保存到: {output_srt_path}")
        return True
        
    except Exception as e:
        print(f"语音识别失败: {e}")
        return False

def extract_subtitle(bvid: str, output_dir: str = "./data") -> Optional[str]:
    """提取视频字幕，优先使用B站API，失败则使用语音识别"""
    print(f"开始提取视频字幕: {bvid}")
    
    # 获取视频信息
    video_info = get_video_info(bvid)
    if not video_info:
        print("无法获取视频信息")
        return None
    
    title = video_info.get("title", "未知标题")
    cid = video_info.get("cid")
    
    print(f"视频标题: {title}")
    print(f"视频cid: {cid}")
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 清理标题中的非法文件名字符
    safe_title = re.sub(r'[<>:"/\\|?*]', '_', title)[:100]
    base_filename = f"{safe_title}_{bvid}"
    srt_path = os.path.join(output_dir, f"{base_filename}.srt")
    
    # 尝试1: 使用B站API获取字幕
    print("尝试从B站API获取字幕...")
    srt_content = get_bilibili_subtitle(bvid, cid)
    
    if srt_content:
        with open(srt_path, "w", encoding="utf-8") as f:
            f.write(srt_content)
        print(f"字幕已保存: {srt_path}")
        return srt_path
    
    # 尝试2: 使用yt-dlp + faster-whisper
    print("B站无字幕，尝试使用语音识别...")
    video_url = f"https://www.bilibili.com/video/{bvid}"
    
    with tempfile.TemporaryDirectory() as tmpdir:
        audio_path = os.path.join(tmpdir, "audio.mp3")
        
        # 下载音频
        if download_audio_with_ytdlp(video_url, audio_path):
            # 语音识别
            if transcribe_with_whisper(audio_path, srt_path):
                return srt_path
            else:
                print("语音识别失败")
                return None
        else:
            print("音频下载失败")
            return None

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="B站字幕提取工具")
    parser.add_argument("bvid", help="B站视频BV号，例如: BV1W3QFBiEwq")
    parser.add_argument("-o", "--output", help="输出目录", default="./data")
    
    args = parser.parse_args()
    
    # 提取纯BV号
    bvid = args.bvid
    if "video/" in bvid:
        import re
        match = re.search(r'video/(BV[0-9A-Za-z]+)', bvid)
        if match:
            bvid = match.group(1)
    
    result = extract_subtitle(bvid, args.output)
    
    if result:
        print(f"字幕提取成功: {result}")
        return 0
    else:
        print("字幕提取失败")
        return 1

if __name__ == "__main__":
    # 临时添加Dict类型提示
    from typing import Dict
    sys.exit(main())
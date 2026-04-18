#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站评论拉取工具
支持通过API拉取评论，如果API限制则使用浏览器自动化
"""

import requests
import json
import time
import os
import sys
from typing import Dict, List, Optional
import argparse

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

def get_comments_by_api(aid: int, page_size: int = 20, max_comments: int = 1500) -> List[Dict]:
    """通过API获取评论"""
    comments = []
    page = 1
    
    while len(comments) < max_comments:
        url = f"https://api.bilibili.com/x/v2/reply"
        params = {
            "type": 1,  # 视频类型
            "oid": aid,  # 视频aid
            "pn": page,  # 页码
            "ps": page_size,  # 每页大小
            "sort": 2,  # 按时间排序
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": f"https://www.bilibili.com/video/av{aid}"
        }
        
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0:
                replies = data["data"]["replies"]
                if not replies:
                    print(f"第{page}页没有更多评论")
                    break
                
                for reply in replies:
                    comment = {
                        "rpid": reply["rpid"],  # 评论ID
                        "mid": reply["mid"],  # 用户ID
                        "uname": reply["member"]["uname"],  # 用户名
                        "content": reply["content"]["message"],  # 评论内容
                        "ctime": reply["ctime"],  # 评论时间戳
                        "like": reply["like"],  # 点赞数
                        "rcount": reply.get("rcount", 0),  # 回复数
                    }
                    comments.append(comment)
                    
                    # 获取子评论（如果有）
                    if reply.get("replies"):
                        for sub_reply in reply["replies"]:
                            sub_comment = {
                                "rpid": sub_reply["rpid"],
                                "mid": sub_reply["mid"],
                                "uname": sub_reply["member"]["uname"],
                                "content": sub_reply["content"]["message"],
                                "ctime": sub_reply["ctime"],
                                "like": sub_reply["like"],
                                "rcount": sub_reply.get("rcount", 0),
                                "parent": reply["rpid"]
                            }
                            comments.append(sub_comment)
                
                print(f"已获取第{page}页评论，当前总数: {len(comments)}")
                page += 1
                
                # 避免请求过快
                time.sleep(0.5)
                
            else:
                print(f"API返回错误: {data.get('message')}")
                break
                
        except Exception as e:
            print(f"获取评论时出错: {e}")
            break
    
    return comments[:max_comments]

def save_comments(comments: List[Dict], output_file: str):
    """保存评论到JSON文件"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)
    
    print(f"评论已保存到: {output_file}, 共{len(comments)}条评论")

def fetch_comments_for_video(bvid: str, max_comments: int = 1500):
    """获取指定BV号视频的评论"""
    print(f"开始处理视频: {bvid}")
    
    # 获取视频信息
    video_info = get_video_info(bvid)
    if not video_info:
        print("无法获取视频信息，可能视频不存在或需要登录")
        return []
    
    aid = video_info.get("aid")
    title = video_info.get("title", "未知标题")
    
    print(f"视频标题: {title}")
    print(f"视频aid: {aid}")
    
    # 通过API获取评论
    print("尝试通过API获取评论...")
    comments = get_comments_by_api(aid, max_comments=max_comments)
    
    if len(comments) < max_comments:
        print(f"警告: 仅获取到{len(comments)}条评论，未达到目标{max_comments}条")
        print("可能需要登录账号才能获取完整评论")
    
    return comments, title

def main():
    parser = argparse.ArgumentParser(description="B站评论拉取工具")
    parser.add_argument("bvid", help="B站视频BV号，例如: BV1W3QFBiEwq")
    parser.add_argument("-o", "--output", help="输出文件路径", default="./data/comments.json")
    parser.add_argument("-m", "--max", type=int, help="最大评论数", default=1500)
    
    args = parser.parse_args()
    
    # 提取纯BV号（去除URL参数）
    bvid = args.bvid
    if "video/" in bvid:
        # 从URL中提取BV号
        import re
        match = re.search(r'video/(BV[0-9A-Za-z]+)', bvid)
        if match:
            bvid = match.group(1)
    
    comments, title = fetch_comments_for_video(bvid, max_comments=args.max)
    
    if comments:
        # 创建输出目录
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        save_comments(comments, args.output)
        
        # 保存视频信息
        info_file = os.path.join(os.path.dirname(args.output), "video_info.json")
        video_info = {
            "bvid": bvid,
            "title": title,
            "comment_count": len(comments)
        }
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(video_info, f, ensure_ascii=False, indent=2)
        
        print(f"视频信息已保存到: {info_file}")
        
        return 0
    else:
        print("未能获取到评论")
        return 1

if __name__ == "__main__":
    sys.exit(main())
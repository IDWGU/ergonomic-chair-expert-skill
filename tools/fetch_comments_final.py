#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站评论拉取工具 - 最终版本
使用 plat=1 参数绕过限制，获取更多评论
"""

import requests
import json
import time
import os
import sys
from typing import Dict, List, Optional
import argparse

def get_video_info(bvid: str) -> Optional[Dict]:
    """获取视频信息"""
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0:
            return data["data"]
        else:
            print(f"获取视频信息失败: {data.get('message')}")
            return None
    except Exception as e:
        print(f"获取视频信息时出错: {e}")
        return None

def fetch_comments_with_plat(aid: int, max_comments: int = 1500) -> List[Dict]:
    """使用plat参数获取评论"""
    comments = []
    page = 1  # 从第1页开始，因为第0页可能被限制
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": f"https://www.bilibili.com/video/av{aid}"
    }
    
    # 首先尝试获取总评论数
    total_count = None
    try:
        test_params = {
            "type": 1,
            "oid": aid,
            "mode": 3,
            "next": 1,
            "plat": 1,
            "ps": 20
        }
        test_url = "https://api.bilibili.com/x/v2/reply/main"
        response = requests.get(test_url, params=test_params, headers=headers, timeout=10)
        data = response.json()
        if data.get("code") == 0:
            cursor = data["data"].get("cursor", {})
            total_count = cursor.get("all_count", 0)
            print(f"总评论数: {total_count}")
    except:
        pass
    
    while len(comments) < max_comments:
        # 两种参数格式都尝试
        params_list = [
            {
                "type": 1,
                "oid": aid,
                "mode": 3,
                "next": page,
                "plat": 1,
                "ps": 20
            },
            {
                "type": 1,
                "oid": aid,
                "mode": 3,
                "pn": page,
                "ps": 20,
                "plat": 1
            }
        ]
        
        success = False
        replies = []
        cursor = {}
        
        for params in params_list:
            url = "https://api.bilibili.com/x/v2/reply/main"
            
            try:
                response = requests.get(url, params=params, headers=headers, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                if data.get("code") == 0:
                    replies = data["data"].get("replies", [])
                    cursor = data["data"].get("cursor", {})
                    success = True
                    break
                else:
                    print(f"参数 {params} 返回错误: {data.get('message')}")
            except Exception as e:
                print(f"请求失败: {e}")
                continue
        
        if not success:
            print(f"第{page}页所有参数都失败，停止获取")
            break
        
        if not replies:
            print(f"第{page}页没有评论，停止获取")
            break
        
        print(f"第{page}页获取到 {len(replies)} 条评论")
        
        for reply in replies:
            comment = {
                "rpid": reply["rpid"],
                "rpid_str": reply.get("rpid_str", str(reply["rpid"])),
                "mid": reply["mid"],
                "mid_str": reply.get("mid_str", str(reply["mid"])),
                "uname": reply["member"]["uname"],
                "content": reply["content"]["message"],
                "ctime": reply["ctime"],
                "like": reply.get("like", 0),
                "rcount": reply.get("rcount", 0),
                "count": reply.get("count", 0),
            }
            comments.append(comment)
            
            # 获取子评论
            if reply.get("replies"):
                for sub_reply in reply["replies"]:
                    sub_comment = {
                        "rpid": sub_reply["rpid"],
                        "rpid_str": sub_reply.get("rpid_str", str(sub_reply["rpid"])),
                        "mid": sub_reply["mid"],
                        "mid_str": sub_reply.get("mid_str", str(sub_reply["mid"])),
                        "uname": sub_reply["member"]["uname"],
                        "content": sub_reply["content"]["message"],
                        "ctime": sub_reply["ctime"],
                        "like": sub_reply.get("like", 0),
                        "rcount": sub_reply.get("rcount", 0),
                        "parent": reply["rpid"],
                        "parent_str": reply.get("rpid_str", str(reply["rpid"]))
                    }
                    comments.append(sub_comment)
        
        # 检查是否还有更多
        if cursor.get("is_end", True):
            print("已到达最后一页")
            break
        
        page += 1
        time.sleep(0.5)  # 避免请求过快
    
    return comments[:max_comments]

def save_comments(comments: List[Dict], output_file: str, bvid: str, title: str):
    """保存评论到文件"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # 保存评论
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)
    
    print(f"评论已保存到: {output_file}")
    print(f"共 {len(comments)} 条评论")
    
    # 保存视频信息
    info_file = os.path.join(os.path.dirname(output_file), f"video_info_{bvid}.json")
    video_info = {
        "bvid": bvid,
        "title": title,
        "comment_count": len(comments),
        "fetch_time": time.time(),
        "fetch_method": "plat_parameter"
    }
    
    with open(info_file, 'w', encoding='utf-8') as f:
        json.dump(video_info, f, ensure_ascii=False, indent=2)
    
    print(f"视频信息已保存到: {info_file}")

def main():
    parser = argparse.ArgumentParser(description="B站评论拉取工具 (最终版本)")
    parser.add_argument("bvid", help="B站视频BV号，例如: BV1W3QFBiEwq")
    parser.add_argument("-o", "--output", help="输出文件路径", default="./data/comments_final.json")
    parser.add_argument("-m", "--max", type=int, help="最大评论数", default=1500)
    
    args = parser.parse_args()
    
    # 提取纯BV号
    bvid = args.bvid
    if "video/" in bvid:
        import re
        match = re.search(r'video/(BV[0-9A-Za-z]+)', bvid)
        if match:
            bvid = match.group(1)
    
    print(f"开始处理视频: {bvid}")
    
    # 获取视频信息
    print("获取视频信息...")
    video_info = get_video_info(bvid)
    if not video_info:
        print("无法获取视频信息")
        sys.exit(1)
    
    aid = video_info.get("aid")
    title = video_info.get("title", "未知标题")
    
    print(f"视频标题: {title}")
    print(f"视频aid: {aid}")
    
    # 获取评论
    print(f"使用plat参数获取评论 (最多{args.max}条)...")
    comments = fetch_comments_with_plat(aid, max_comments=args.max)
    
    if comments:
        save_comments(comments, args.output, bvid, title)
        
        if len(comments) < args.max:
            print(f"实际获取{len(comments)}条评论，未达到目标{args.max}条")
        
        return 0
    else:
        print("未能获取到评论")
        return 1

if __name__ == "__main__":
    sys.exit(main())
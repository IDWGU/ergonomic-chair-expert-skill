#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站评论拉取工具（支持登录）
使用登录后的cookies获取完整评论
"""

import requests
import json
import time
import os
import sys
from typing import Dict, List, Optional
import argparse

def load_cookies() -> Optional[Dict]:
    """加载已保存的cookies"""
    cookies_file = "./data/bilibili_cookies.json"
    
    if not os.path.exists(cookies_file):
        print(f"Cookies文件不存在: {cookies_file}")
        print("请先运行 bilibili_login.py 登录")
        return None
    
    try:
        with open(cookies_file, 'r', encoding='utf-8') as f:
            cookies_dict = json.load(f)
        return cookies_dict
    except Exception as e:
        print(f"加载cookies失败: {e}")
        return None

def create_session() -> Optional[requests.Session]:
    """创建带有cookies的session"""
    cookies_dict = load_cookies()
    if not cookies_dict:
        return None
    
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    })
    
    for cookie_name, cookie_value in cookies_dict.items():
        session.cookies.set(cookie_name, cookie_value)
    
    # 测试登录状态
    if test_login(session):
        return session
    else:
        print("登录状态已失效，请重新登录")
        return None

def test_login(session: requests.Session) -> bool:
    """测试登录是否成功"""
    url = "https://api.bilibili.com/x/web-interface/nav"
    
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0 and data["data"].get("isLogin"):
            print(f"登录状态: 成功! 用户名: {data['data'].get('uname', '未知')}")
            return True
        else:
            print("登录状态: 失败")
            return False
    except Exception as e:
        print(f"测试登录状态时出错: {e}")
        return False

def get_video_info(bvid: str, session: requests.Session) -> Dict:
    """获取视频信息，包括aid和cid"""
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    
    try:
        response = session.get(url, timeout=10)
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

def get_comments_with_login(aid: int, session: requests.Session, page_size: int = 20, max_comments: int = 1500) -> List[Dict]:
    """使用登录session获取评论"""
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
        
        try:
            response = session.get(url, params=params, timeout=10)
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
                time.sleep(0.3)
                
            else:
                print(f"API返回错误: {data.get('message')}")
                # 如果是权限错误，可能是需要登录
                if data.get("code") == -401:
                    print("可能是登录状态失效，请重新登录")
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

def main():
    parser = argparse.ArgumentParser(description="B站评论拉取工具（支持登录）")
    parser.add_argument("bvid", help="B站视频BV号，例如: BV1W3QFBiEwq")
    parser.add_argument("-o", "--output", help="输出文件路径", default="./data/comments_with_login.json")
    parser.add_argument("-m", "--max", type=int, help="最大评论数", default=1500)
    
    args = parser.parse_args()
    
    # 提取纯BV号（去除URL参数）
    bvid = args.bvid
    if "video/" in bvid:
        import re
        match = re.search(r'video/(BV[0-9A-Za-z]+)', bvid)
        if match:
            bvid = match.group(1)
    
    print(f"开始处理视频: {bvid}")
    
    # 创建登录session
    print("检查登录状态...")
    session = create_session()
    if not session:
        print("请先运行 bilibili_login.py 登录B站")
        sys.exit(1)
    
    # 获取视频信息
    video_info = get_video_info(bvid, session)
    if not video_info:
        print("无法获取视频信息")
        sys.exit(1)
    
    aid = video_info.get("aid")
    title = video_info.get("title", "未知标题")
    
    print(f"视频标题: {title}")
    print(f"视频aid: {aid}")
    
    # 获取评论
    print("使用登录状态获取评论...")
    comments = get_comments_with_login(aid, session, max_comments=args.max)
    
    if comments:
        # 保存评论
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        save_comments(comments, args.output)
        
        # 保存视频信息
        info_file = os.path.join(os.path.dirname(args.output), "video_info_with_login.json")
        video_info = {
            "bvid": bvid,
            "title": title,
            "comment_count": len(comments),
            "fetch_time": time.time()
        }
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(video_info, f, ensure_ascii=False, indent=2)
        
        print(f"视频信息已保存到: {info_file}")
        
        if len(comments) < args.max:
            print(f"实际获取{len(comments)}条评论，未达到目标{args.max}条")
        
        return 0
    else:
        print("未能获取到评论")
        return 1

if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加载保存的浏览器状态并测试
"""

import json
import requests
import os
import sys

def load_auth_state(filepath: str):
    """加载保存的认证状态"""
    with open(filepath, 'r', encoding='utf-8') as f:
        state = json.load(f)
    
    return state

def create_session_from_state(state: dict) -> requests.Session:
    """从状态创建requests session"""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    })
    
    # 设置cookies
    cookies = state.get("cookies", [])
    for cookie in cookies:
        session.cookies.set(
            cookie.get("name", ""),
            cookie.get("value", ""),
            domain=cookie.get("domain", ""),
            path=cookie.get("path", "/")
        )
    
    return session

def test_session(session: requests.Session) -> bool:
    """测试session是否已登录"""
    url = "https://api.bilibili.com/x/web-interface/nav"
    
    try:
        response = session.get(url, timeout=10)
        data = response.json()
        
        if data.get("code") == 0 and data["data"].get("isLogin"):
            print(f"✅ 登录状态: 成功!")
            print(f"   用户名: {data['data'].get('uname', '未知')}")
            print(f"   硬币: {data['data'].get('money', 0)}")
            return True
        else:
            print(f"❌ 登录状态: 失败 - {data.get('message', '未知错误')}")
            return False
    except Exception as e:
        print(f"❌ 测试时出错: {e}")
        return False

def fetch_comments(session: requests.Session, bvid: str = "BV1W3QFBiEwq", max_comments: int = 1500) -> list:
    """获取评论"""
    print(f"开始获取视频 {bvid} 的评论...")
    
    # 获取视频信息
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    
    try:
        response = session.get(url, timeout=10)
        data = response.json()
        
        if data.get("code") != 0:
            print(f"❌ 获取视频信息失败: {data.get('message')}")
            return []
        
        aid = data["data"]["aid"]
        title = data["data"]["title"]
        print(f"✅ 视频信息: {title}")
        print(f"   视频aid: {aid}")
        
        # 获取评论
        comments = []
        page = 1
        page_size = 20
        
        while len(comments) < max_comments:
            comments_url = "https://api.bilibili.com/x/v2/reply"
            params = {
                "type": 1,
                "oid": aid,
                "pn": page,
                "ps": page_size,
                "sort": 2,
            }
            
            response = session.get(comments_url, params=params, timeout=10)
            data = response.json()
            
            if data.get("code") != 0:
                print(f"❌ 获取评论失败 (第{page}页): {data.get('message')}")
                break
            
            replies = data["data"]["replies"]
            if not replies:
                print(f"第{page}页没有更多评论")
                break
            
            for reply in replies:
                comment = {
                    "rpid": reply["rpid"],
                    "mid": reply["mid"],
                    "uname": reply["member"]["uname"],
                    "content": reply["content"]["message"],
                    "ctime": reply["ctime"],
                    "like": reply["like"],
                    "rcount": reply.get("rcount", 0),
                }
                comments.append(comment)
                
                # 获取子评论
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
                        comments.append(sub_reply)
            
            print(f"已获取第{page}页评论，当前总数: {len(comments)}")
            page += 1
            
            # 避免请求过快
            import time
            time.sleep(0.3)
        
        return comments[:max_comments]
        
    except Exception as e:
        print(f"❌ 获取评论时出错: {e}")
        return []

def save_comments(comments: list, output_file: str):
    """保存评论到文件"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 评论已保存到: {output_file}")
    print(f"   共 {len(comments)} 条评论")

def main():
    """主函数"""
    state_file = "./bilibili_auth_state.json"
    
    if not os.path.exists(state_file):
        print(f"❌ 状态文件不存在: {state_file}")
        print("请先运行 playwright-cli state-save 保存状态")
        return 1
    
    print("=== 加载浏览器状态 ===")
    
    # 加载状态
    try:
        state = load_auth_state(state_file)
        print(f"✅ 状态文件加载成功")
        print(f"   cookies数量: {len(state.get('cookies', []))}")
        print(f"   origins数量: {len(state.get('origins', []))}")
    except Exception as e:
        print(f"❌ 加载状态文件失败: {e}")
        return 1
    
    # 创建session
    session = create_session_from_state(state)
    
    # 测试登录状态
    print("\n=== 测试登录状态 ===")
    if not test_session(session):
        print("❌ 状态无效，需要重新登录")
        return 1
    
    # 获取评论
    print("\n=== 获取评论 ===")
    comments = fetch_comments(session, max_comments=1500)
    
    if comments:
        # 保存评论
        output_file = "./data/comments_full.json"
        save_comments(comments, output_file)
        
        # 保存视频信息
        info_file = "./data/video_info_full.json"
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump({
                "bvid": "BV1W3QFBiEwq",
                "comment_count": len(comments),
                "fetch_time": "2026-04-18"
            }, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 视频信息已保存到: {info_file}")
        
        return 0
    else:
        print("❌ 未能获取到评论")
        return 1

if __name__ == "__main__":
    sys.exit(main())
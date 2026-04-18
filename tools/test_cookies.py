#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试cookies是否有效
"""

import requests
import json
import os
import sys

def parse_cookies_file(filepath: str) -> dict:
    """解析playwright-cli输出的cookies文件"""
    cookies = {}
    
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    for line in lines:
        line = line.strip()
        if '=' in line and '(' in line:
            # 格式: key=value (domain: ..., path: ...)
            key_value = line.split(' ')[0]
            if '=' in key_value:
                key, value = key_value.split('=', 1)
                cookies[key] = value
    
    return cookies

def test_cookies(cookies_dict: dict) -> bool:
    """测试cookies是否有效"""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    })
    
    for key, value in cookies_dict.items():
        session.cookies.set(key, value)
    
    # 测试登录状态
    url = "https://api.bilibili.com/x/web-interface/nav"
    
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0 and data["data"].get("isLogin"):
            print(f"✅ Cookies有效! 用户名: {data['data'].get('uname', '未知')}")
            print(f"   硬币: {data['data'].get('money', 0)}")
            print(f"   等级: {data['data'].get('level_info', {}).get('current_level', 0)}")
            return True
        else:
            print(f"❌ Cookies无效: {data.get('message', '未知错误')}")
            return False
    except Exception as e:
        print(f"❌ 测试时出错: {e}")
        return False

def test_video_comments(cookies_dict: dict, bvid: str = "BV1W3QFBiEwq") -> bool:
    """测试获取视频评论"""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": f"https://www.bilibili.com/video/{bvid}"
    })
    
    for key, value in cookies_dict.items():
        session.cookies.set(key, value)
    
    # 获取视频信息
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    
    try:
        response = session.get(url, timeout=10)
        data = response.json()
        
        if data.get("code") == 0:
            aid = data["data"]["aid"]
            title = data["data"]["title"]
            print(f"✅ 成功获取视频信息: {title}")
            print(f"   视频aid: {aid}")
            
            # 获取评论
            comments_url = "https://api.bilibili.com/x/v2/reply"
            params = {
                "type": 1,
                "oid": aid,
                "pn": 1,
                "ps": 20,
                "sort": 2,
            }
            
            comments_response = session.get(comments_url, params=params, timeout=10)
            comments_data = comments_response.json()
            
            if comments_data.get("code") == 0:
                count = comments_data["data"]["page"]["count"]
                replies = comments_data["data"]["replies"]
                print(f"✅ 评论总数: {count}")
                print(f"   第一页评论数: {len(replies)}")
                
                if len(replies) > 0:
                    print("   第一条评论示例:")
                    print(f"       用户: {replies[0]['member']['uname']}")
                    print(f"       内容: {replies[0]['content']['message'][:100]}...")
                
                return True, count
            else:
                print(f"❌ 获取评论失败: {comments_data.get('message')}")
                return False, 0
        else:
            print(f"❌ 获取视频信息失败: {data.get('message')}")
            return False, 0
    except Exception as e:
        print(f"❌ 测试评论时出错: {e}")
        return False, 0

def main():
    """主函数"""
    cookies_file = "./data/cookies_temp.txt"
    
    if not os.path.exists(cookies_file):
        print(f"❌ Cookies文件不存在: {cookies_file}")
        return 1
    
    print("=== 测试Cookies有效性 ===")
    
    # 解析cookies
    cookies = parse_cookies_file(cookies_file)
    print(f"解析到 {len(cookies)} 个cookies:")
    for key in cookies.keys():
        print(f"   {key}")
    
    if not cookies:
        print("❌ 未解析到有效cookies")
        return 1
    
    # 测试登录状态
    print("\n1. 测试登录状态...")
    login_ok = test_cookies(cookies)
    
    print("\n2. 测试评论获取...")
    comments_ok, count = test_video_comments(cookies)
    
    if login_ok and comments_ok:
        print("\n✅ 所有测试通过!")
        print(f"   可以使用这些cookies获取最多{count}条评论")
        
        # 保存cookies到标准格式
        output_file = "./data/bilibili_cookies_valid.json"
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)
        print(f"   Cookies已保存到: {output_file}")
        
        return 0
    else:
        print("\n❌ 测试失败，需要重新登录")
        return 1

if __name__ == "__main__":
    sys.exit(main())
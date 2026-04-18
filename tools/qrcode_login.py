#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站二维码登录工具
不依赖浏览器，直接使用API获取二维码
"""

import requests
import json
import time
import os
import sys
import webbrowser
from typing import Dict, Optional

def get_qrcode_and_key() -> Optional[Dict]:
    """获取登录二维码和key"""
    url = "https://passport.bilibili.com/x/passport-login/web/qrcode/generate"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0:
            qrcode_url = data["data"]["url"]
            qrcode_key = data["data"]["qrcode_key"]
            
            # 生成二维码图片
            import qrcode
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(qrcode_url)
            qr.make(fit=True)
            
            qr_img = qr.make_image(fill_color="black", back_color="white")
            qr_img_path = "./data/bilibili_qrcode.png"
            os.makedirs(os.path.dirname(qr_img_path), exist_ok=True)
            qr_img.save(qr_img_path)
            
            print(f"二维码已保存到: {qr_img_path}")
            print(f"请用手机B站APP扫描二维码登录")
            
            # 在浏览器中打开二维码
            webbrowser.open(f"file://{os.path.abspath(qr_img_path)}")
            
            return {
                "qrcode_url": qrcode_url,
                "qrcode_key": qrcode_key,
                "qrcode_image": qr_img_path
            }
        else:
            print(f"获取二维码失败: {data.get('message')}")
            return None
    except Exception as e:
        print(f"获取二维码时出错: {e}")
        # 如果qrcode库不存在，使用文本显示
        try:
            response = requests.get(url, headers=headers, timeout=10)
            data = response.json()
            if data.get("code") == 0:
                qrcode_url = data["data"]["url"]
                print(f"请用手机B站APP扫描以下链接生成的二维码:")
                print(f"二维码链接: {qrcode_url}")
                print("或访问: https://www.bilibili.com")
                return {
                    "qrcode_url": qrcode_url,
                    "qrcode_key": data["data"]["qrcode_key"],
                    "qrcode_image": None
                }
        except:
            pass
        return None

def poll_qrcode_status(qrcode_key: str) -> Optional[Dict]:
    """轮询二维码状态"""
    url = "https://passport.bilibili.com/x/passport-login/web/qrcode/poll"
    params = {"qrcode_key": qrcode_key}
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0:
            return data["data"]
        else:
            print(f"轮询失败: {data.get('message')}")
            return None
    except Exception as e:
        print(f"轮询二维码状态时出错: {e}")
        return None

def save_cookies(cookies_dict: Dict, filename: str):
    """保存cookies到文件"""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(cookies_dict, f, ensure_ascii=False, indent=2)
    
    print(f"Cookies已保存到: {filename}")

def test_cookies(cookies_dict: Dict) -> bool:
    """测试cookies是否有效"""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    
    for cookie_name, cookie_value in cookies_dict.items():
        session.cookies.set(cookie_name, cookie_value)
    
    # 测试登录状态
    url = "https://api.bilibili.com/x/web-interface/nav"
    
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") == 0 and data["data"].get("isLogin"):
            print(f"登录测试成功! 用户名: {data['data'].get('uname', '未知')}")
            return True
        else:
            print("登录测试失败")
            return False
    except Exception as e:
        print(f"测试登录时出错: {e}")
        return False

def qrcode_login() -> Optional[Dict]:
    """二维码登录主流程"""
    print("=== B站二维码登录 ===")
    
    # 获取二维码
    print("获取登录二维码...")
    qrcode_data = get_qrcode_and_key()
    if not qrcode_data:
        print("获取二维码失败")
        return None
    
    qrcode_key = qrcode_data["qrcode_key"]
    
    print("请用手机B站APP扫描二维码...")
    print("等待扫描...")
    
    # 轮询状态
    for i in range(60):  # 最多等待2分钟
        time.sleep(3)
        print(f"等待中... ({i*3}秒)")
        
        status_data = poll_qrcode_status(qrcode_key)
        if not status_data:
            continue
        
        status_code = status_data.get("code", -1)
        
        if status_code == 0:  # 登录成功
            print("登录成功!")
            
            # 提取cookies
            cookies_info = status_data.get("cookie_info", {})
            cookies = cookies_info.get("cookies", {})
            
            # 转换为字典格式
            cookies_dict = {}
            for cookie in cookies:
                if isinstance(cookie, dict) and "name" in cookie and "value" in cookie:
                    cookies_dict[cookie["name"]] = cookie["value"]
                elif isinstance(cookie, str) and "=" in cookie:
                    # 可能是字符串格式
                    key_value = cookie.split(";")[0]
                    if "=" in key_value:
                        key, value = key_value.split("=", 1)
                        cookies_dict[key.strip()] = value.strip()
            
            if cookies_dict:
                # 测试cookies
                if test_cookies(cookies_dict):
                    return {
                        "cookies": cookies_dict,
                        "status": "success"
                    }
                else:
                    print("cookies测试失败")
                    return None
            else:
                print("未获取到有效cookies")
                return None
            
        elif status_code == 86038:  # 二维码过期
            print("二维码已过期，重新生成...")
            qrcode_data = get_qrcode_and_key()
            if qrcode_data:
                qrcode_key = qrcode_data["qrcode_key"]
            else:
                return None
                
        elif status_code == 86090:  # 已扫码未确认
            print("已扫码，请在手机上确认登录...")
            
        elif status_code == 86101:  # 未扫码
            continue
    
    print("登录超时")
    return None

def main():
    """主函数"""
    print("开始B站二维码登录流程...")
    
    # 尝试登录
    login_result = qrcode_login()
    
    if login_result and "cookies" in login_result:
        cookies = login_result["cookies"]
        
        # 保存cookies
        cookies_file = "./data/bilibili_cookies_qrcode.json"
        save_cookies(cookies, cookies_file)
        
        print(f"登录成功! Cookies已保存到: {cookies_file}")
        print(f"共获取 {len(cookies)} 个cookies")
        
        # 测试获取评论
        print("\n测试获取评论...")
        test_get_comments(cookies)
        
        return 0
    else:
        print("登录失败")
        return 1

def test_get_comments(cookies_dict: Dict):
    """测试用cookies获取评论"""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    
    for cookie_name, cookie_value in cookies_dict.items():
        session.cookies.set(cookie_name, cookie_value)
    
    # 测试视频信息获取
    bvid = "BV1W3QFBiEwq"
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    
    try:
        response = session.get(url, timeout=10)
        data = response.json()
        
        if data.get("code") == 0:
            aid = data["data"]["aid"]
            title = data["data"]["title"]
            print(f"成功获取视频信息: {title}")
            print(f"视频aid: {aid}")
            
            # 测试评论获取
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
                print(f"评论总数: {count}")
                print(f"第一页评论数: {len(replies)}")
                
                if len(replies) > 0:
                    print("第一条评论示例:")
                    print(f"用户: {replies[0]['member']['uname']}")
                    print(f"内容: {replies[0]['content']['message'][:50]}...")
                return True
            else:
                print(f"获取评论失败: {comments_data.get('message')}")
                return False
        else:
            print(f"获取视频信息失败: {data.get('message')}")
            return False
    except Exception as e:
        print(f"测试时出错: {e}")
        return False

if __name__ == "__main__":
    sys.exit(main())
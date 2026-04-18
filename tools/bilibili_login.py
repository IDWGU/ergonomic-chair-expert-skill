#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站登录工具 - 使用cookies模拟登录
"""

import requests
import json
import time
import os
import sys
from typing import Dict, Optional

def get_qrcode() -> Optional[Dict]:
    """获取B站登录二维码"""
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
            return {
                "qrcode_url": data["data"]["url"],
                "qrcode_key": data["data"]["qrcode_key"]
            }
        else:
            print(f"获取二维码失败: {data.get('message')}")
            return None
    except Exception as e:
        print(f"获取二维码时出错: {e}")
        return None

def check_qrcode_status(qrcode_key: str) -> Dict:
    """检查二维码扫描状态"""
    url = "https://passport.bilibili.com/x/passport-login/web/qrcode/poll"
    params = {"qrcode_key": qrcode_key}
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"检查二维码状态时出错: {e}")
        return {"code": -1, "message": str(e)}

def save_cookies(cookies: requests.cookies.RequestsCookieJar, filename: str):
    """保存cookies到文件"""
    cookies_dict = {}
    for cookie in cookies:
        cookies_dict[cookie.name] = cookie.value
    
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(cookies_dict, f, indent=2)
    
    print(f"Cookies已保存到: {filename}")

def load_cookies(filename: str) -> Optional[Dict]:
    """从文件加载cookies"""
    if not os.path.exists(filename):
        return None
    
    try:
        with open(filename, 'r') as f:
            cookies_dict = json.load(f)
        return cookies_dict
    except Exception as e:
        print(f"加载cookies失败: {e}")
        return None

def login_with_qrcode() -> Optional[Dict]:
    """通过二维码登录B站"""
    print("开始B站二维码登录流程...")
    
    # 获取二维码
    qrcode_data = get_qrcode()
    if not qrcode_data:
        return None
    
    qrcode_url = qrcode_data["qrcode_url"]
    qrcode_key = qrcode_data["qrcode_key"]
    
    print(f"请用手机B站APP扫描以下二维码登录:")
    print(f"二维码链接: {qrcode_url}")
    print("或直接访问: https://www.bilibili.com")
    print("等待扫描...")
    
    # 等待扫描
    for i in range(60):  # 最多等待60秒
        time.sleep(3)
        print(f"等待中... ({i*3}秒)")
        
        status_data = check_qrcode_status(qrcode_key)
        if status_data.get("code") == 0:
            status = status_data["data"]["code"]
            
            if status == 0:  # 待扫描
                continue
            elif status == 86038:  # 二维码过期
                print("二维码已过期，重新生成...")
                qrcode_data = get_qrcode()
                if qrcode_data:
                    qrcode_url = qrcode_data["qrcode_url"]
                    qrcode_key = qrcode_data["qrcode_key"]
                    print(f"新二维码链接: {qrcode_url}")
                else:
                    return None
            elif status == 86090:  # 已扫码未确认
                print("已扫码，请在手机上确认登录...")
            elif status == 86101:  # 未扫码
                continue
            elif status == 0 and status_data["data"].get("refresh_token"):
                # 登录成功
                print("登录成功!")
                
                # 获取cookies
                session = requests.Session()
                session.headers.update({
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                })
                
                # 设置cookies
                for cookie_name, cookie_value in status_data["data"].get("cookie_info", {}).get("cookies", {}).items():
                    session.cookies.set(cookie_name, cookie_value)
                
                return {
                    "cookies": session.cookies.get_dict(),
                    "session": session
                }
    
    print("登录超时")
    return None

def test_login(session: requests.Session) -> bool:
    """测试登录是否成功"""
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
        print(f"登录测试时出错: {e}")
        return False

def main():
    """主函数"""
    cookies_file = "./data/bilibili_cookies.json"
    
    # 尝试加载已有的cookies
    print("尝试加载已有cookies...")
    cookies_dict = load_cookies(cookies_file)
    
    if cookies_dict:
        # 测试已有cookies
        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })
        
        for cookie_name, cookie_value in cookies_dict.items():
            session.cookies.set(cookie_name, cookie_value)
        
        if test_login(session):
            print("使用已有cookies登录成功!")
            return session
        else:
            print("已有cookies已失效，需要重新登录")
    
    # 需要重新登录
    print("开始新的登录流程...")
    login_result = login_with_qrcode()
    
    if login_result and "session" in login_result:
        session = login_result["session"]
        
        if test_login(session):
            # 保存cookies
            save_cookies(session.cookies, cookies_file)
            print("登录成功，cookies已保存")
            return session
        else:
            print("登录测试失败")
            return None
    else:
        print("登录失败")
        return None

if __name__ == "__main__":
    session = main()
    if session:
        print("B站登录成功!")
    else:
        print("B站登录失败")
        sys.exit(1)
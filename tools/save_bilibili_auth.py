#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
保存B站登录状态（使用playwright-cli）
"""

import subprocess
import json
import os
import time
import sys

def wait_for_login() -> bool:
    """等待用户手动登录"""
    print("请在弹出的浏览器窗口中登录B站账号...")
    print("登录成功后，请按回车键继续")
    print("等待登录...")
    
    # 检查当前页面是否为登录成功页面
    for i in range(60):  # 最多等待5分钟
        # 获取当前页面URL
        try:
            result = subprocess.run(
                ["playwright-cli", "eval", "window.location.href"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                current_url = result.stdout.strip()
                print(f"当前页面: {current_url}")
                
                # 检查是否登录成功（跳转到主页或其他非登录页面）
                if "passport.bilibili.com/login" not in current_url:
                    print(f"检测到已离开登录页面，可能已登录成功")
                    return True
        
        except Exception as e:
            print(f"检查页面时出错: {e}")
        
        time.sleep(5)
        print(f"等待中... ({i*5}秒)")
    
    print("等待超时")
    return False

def save_auth_state() -> bool:
    """保存登录状态"""
    print("保存登录状态...")
    
    # 保存状态到文件
    try:
        result = subprocess.run(
            ["playwright-cli", "state-save", "bilibili_auth.json"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("登录状态已保存到: bilibili_auth.json")
            return True
        else:
            print(f"保存状态失败: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"保存状态时出错: {e}")
        return False

def save_cookies() -> bool:
    """保存cookies到文件"""
    print("保存cookies...")
    
    # 获取cookies
    try:
        result = subprocess.run(
            ["playwright-cli", "cookie-list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            # 解析cookies输出
            cookies = {}
            lines = result.stdout.strip().split('\n')
            
            for line in lines:
                if '=' in line and '(' in line:
                    # 解析格式: key=value (domain: ..., path: ...)
                    key_value = line.split(' ')[0]
                    key, value = key_value.split('=', 1)
                    cookies[key] = value
            
            # 保存到文件
            os.makedirs("./data", exist_ok=True)
            with open("./data/bilibili_cookies_playwright.json", "w") as f:
                json.dump(cookies, f, indent=2)
            
            print(f"Cookies已保存到: ./data/bilibili_cookies_playwright.json")
            print(f"共保存 {len(cookies)} 个cookies")
            return True
        else:
            print(f"获取cookies失败: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"保存cookies时出错: {e}")
        return False

def test_login() -> bool:
    """测试登录状态"""
    print("测试登录状态...")
    
    # 导航到个人中心页面
    try:
        result = subprocess.run(
            ["playwright-cli", "goto", "https://api.bilibili.com/x/web-interface/nav"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            # 获取页面内容
            result_eval = subprocess.run(
                ["playwright-cli", "eval", "document.body.textContent"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result_eval.returncode == 0:
                try:
                    data = json.loads(result_eval.stdout.strip())
                    if data.get("code") == 0 and data["data"].get("isLogin"):
                        print(f"登录测试成功! 用户名: {data['data'].get('uname', '未知')}")
                        return True
                    else:
                        print("登录测试失败: 未登录状态")
                        return False
                except:
                    print("无法解析API响应")
                    return False
        
        return False
    
    except Exception as e:
        print(f"测试登录时出错: {e}")
        return False

def main():
    print("=== B站登录状态保存工具 ===")
    
    # 等待用户登录
    if not wait_for_login():
        print("等待登录超时")
        sys.exit(1)
    
    # 测试登录状态
    if not test_login():
        print("登录状态测试失败，可能未正确登录")
        # 继续尝试保存，可能仍有部分cookies
    
    # 保存cookies
    if save_cookies():
        print("Cookies保存成功")
    else:
        print("Cookies保存失败")
    
    # 保存完整状态
    if save_auth_state():
        print("完整登录状态保存成功")
    else:
        print("完整登录状态保存失败")
    
    print("=== 完成 ===")
    print("现在可以运行 fetch_comments_with_login.py 获取评论了")
    
    # 关闭浏览器
    try:
        subprocess.run(["playwright-cli", "close"], timeout=10)
        print("浏览器已关闭")
    except:
        pass

if __name__ == "__main__":
    main()
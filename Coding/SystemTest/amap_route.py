#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高德静态地图 API 故障排查与修复
错误码：20003 UNKNOWN_ERROR
"""

import requests
import json


def diagnose_error(key: str):
    """诊断 20003 错误原因"""
    
    print("=" * 60)
    print("🔍 诊断 20003 错误")
    print("=" * 60)
    
    # 20003 常见原因：
    reasons = [
        "1. Key 类型错误（创建了 JS API Key，但用于 Web 服务）",
        "2. Key 未启用静态地图服务",
        "3. Key 被删除或禁用",
        "4. 请求参数格式错误",
        "5. 账户欠费或额度用完"
    ]
    
    print("\n可能原因：")
    for r in reasons:
        print(f"  {r}")
    
    print("\n" + "-" * 60)
    print("解决方案：")
    print("-" * 60)
    
    # 测试 1：检查 Key 基本信息
    print("\n【测试 1】检查 IP 定位 API（最简单的 Web 服务）")
    ip_url = "https://restapi.amap.com/v3/ip"
    ip_params = {"key": key}
    
    try:
        resp = requests.get(ip_url, params=ip_params, timeout=10)
        data = resp.json()
        print(f"  状态: {data.get('status')}")
        print(f"  信息: {data.get('info')}")
        print(f"  信息码: {data.get('infocode')}")
        
        if data.get('status') == '1':
            print("  ✅ Key 有效，但静态地图可能未启用")
        else:
            print(f"  ❌ Key 无效或过期：{data.get('info')}")
    except Exception as e:
        print(f"  请求失败: {e}")
    
    # 测试 2：尝试不同的静态地图参数格式
    print("\n【测试 2】尝试简化版静态地图请求")
    
    # 方式 A：最简参数
    simple_tests = [
        {
            "name": "方式A：最简参数",
            "url": "https://restapi.amap.com/v3/staticmap",
            "params": {"key": key, "size": "400*300"}
        },
        {
            "name": "方式B：加中心点",
            "url": "https://restapi.amap.com/v3/staticmap",
            "params": {"key": key, "size": "400*300", "center": "116.40,39.90", "zoom": "10"}
        },
        {
            "name": "方式C：加标记",
            "url": "https://restapi.amap.com/v3/staticmap",
            "params": {"key": key, "size": "400*300", "markers": "mid,0xFF0000,A:116.40,39.90"}
        }
    ]
    
    for test in simple_tests:
        print(f"\n  {test['name']}")
        try:
            resp = requests.get(test['url'], params=test['params'], timeout=10)
            content_type = resp.headers.get('Content-Type', '')
            
            if 'image' in content_type:
                print(f"    ✅ 成功！返回图片 ({len(resp.content)} bytes)")
                # 保存成功图片
                with open(f"success_{test['name'][:3]}.png", "wb") as f:
                    f.write(resp.content)
                print(f"    已保存图片")
            else:
                data = resp.json()
                print(f"    ❌ 失败: {data.get('info')} (code: {data.get('infocode')})")
        except Exception as e:
            print(f"    错误: {e}")
    
    print("\n" + "=" * 60)
    print("🔧 修复步骤")
    print("=" * 60)
    print("""
1. 【检查 Key 类型】
   - 访问: https://lbs.amap.com/dev/key
   - 查看您的 Key 的"服务平台"列
   - 必须为: "Web服务" 或 "服务端"
   - 如果是 "JS API"，必须重新创建！

2. 【启用静态地图服务】
   - 访问: https://lbs.amap.com/dev/key
   - 找到您的应用，点击"设置"或"扩展"
   - 确保"静态地图"已勾选启用

3. 【重新创建正确的 Key】
   - 点击"创建新应用"
   - 应用名称: 任意
   - 应用类型: 出行
   - 【关键】服务平台: 选择 "Web服务"
   - 启用服务: 勾选 "静态地图"
   - 提交后复制新的 Key

4. 【验证新 Key】
   - 替换代码中的 KEY 变量
   - 重新运行测试
    """)


def create_correct_key_guide():
    """图文指导：如何创建正确的 Key"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║           正确创建高德 Key 的步骤（图文版）                  ║
╚══════════════════════════════════════════════════════════════╝

步骤 1: 登录高德开放平台
  🔗 https://lbs.amap.com/
  👤 使用支付宝或手机号登录

步骤 2: 进入控制台
  点击右上角 "控制台" 按钮

步骤 3: 创建应用
  点击 "应用管理" → "我的应用" → "创建新应用"
  
  填写信息：
  ┌─────────────────────────────────────┐
  │ 应用名称: 旅游路线规划              │
  │ 应用类型: 出行                      │
  └─────────────────────────────────────┘

步骤 4: 添加 Key（⚠️ 关键步骤）
  点击 "添加" → "Key"
  
  填写信息：
  ┌─────────────────────────────────────┐
  │ Key 名称: 静态地图Key               │
  │ 服务平台: 【必须选】Web服务  ⚠️     │  ← 不要选 JS API!
  │ 启用服务: ☑ 静态地图                │
  │         ☑ IP定位（可选）            │
  │         ☑ 地理编码（可选）          │
  └─────────────────────────────────────┘

步骤 5: 复制 Key
  创建成功后，复制 Key 字符串（32位字符）
  
  示例格式：a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p

步骤 6: 测试
  将 Key 填入代码，运行测试
    """)


def workaround_solution():
    """替代方案：如果静态地图无法使用"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║              替代方案：使用 JS API 截图方案                   ║
╚══════════════════════════════════════════════════════════════╝

如果 Web 服务静态地图无法使用，可以用以下替代：

方案 1: 使用高德 JS API + 截图
─────────────────────────────────
1. 创建 JS API Key（这个通常可以）
2. 在 HTML 页面中显示地图
3. 使用 html2canvas 或 puppeteer 截图

优点：功能更丰富，可交互
缺点：需要浏览器环境

方案 2: 使用其他地图服务
─────────────────────────────────
• 百度静态地图：http://api.map.baidu.com/staticimage/v2
• 腾讯位置服务：https://apis.map.qq.com/ws/staticmap/v2/
• Mapbox Static API（需国际信用卡）

方案 3: 使用 Python 地图库
─────────────────────────────────
• Folium（基于 Leaflet）：生成交互式 HTML 地图
• Plotly + Mapbox：静态/动态地图
• GeoPandas + Contextily：离线地图切片

推荐：Folium（免费，无需 Key）
─────────────────────────────────
pip install folium

import folium
m = folium.Map(location=[30.25, 120.15], zoom_start=12)
folium.PolyLine([(30.25, 120.15), (30.24, 120.14)]).add_to(m)
m.save("map.html")
    """)


def test_with_browser_headers():
    """尝试模拟浏览器请求（有时可绕过限制）"""
    print("\n" + "=" * 60)
    print("🧪 额外测试：模拟浏览器请求")
    print("=" * 60)
    
    KEY = input("请输入您的高德 Key 进行测试：").strip()
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.0",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
        "Referer": "https://lbs.amap.com/"
    }
    
    url = "https://restapi.amap.com/v3/staticmap"
    params = {
        "key": KEY,
        "size": "600*400",
        "zoom": "11",
        "center": "120.15,30.25"
    }
    
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        content_type = resp.headers.get('Content-Type', '')
        
        print(f"状态码: {resp.status_code}")
        print(f"Content-Type: {content_type}")
        
        if 'image' in content_type:
            with open("test_browser.png", "wb") as f:
                f.write(resp.content)
            print(f"✅ 成功！图片已保存: test_browser.png ({len(resp.content)} bytes)")
        else:
            print(f"响应内容: {resp.text[:200]}")
    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║     高德静态地图 20003 错误修复工具                           ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    your_key = input("请输入您的高德 Key（按回车跳过）：").strip()
    
    if your_key:
        diagnose_error(your_key)
    else:
        print("未提供 Key，显示通用解决方案...")
        create_correct_key_guide()
        print("\n")
        workaround_solution()
    
    print("\n" + "=" * 60)
    print("额外测试选项：")
    print("=" * 60)
    choice = input("是否尝试浏览器模拟测试？(y/n)：").strip().lower()
    if choice == 'y':
        test_with_browser_headers()
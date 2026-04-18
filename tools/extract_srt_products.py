#!/usr/bin/env python3
"""
从B站字幕文件中提取产品信息和名称
"""

import re
from collections import defaultdict, Counter

def parse_srt(srt_file):
    """解析SRT字幕文件"""
    with open(srt_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 按空行分割
    blocks = re.split(r'\n\n+', content.strip())
    
    subtitles = []
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            # 第一行是序号，第二行是时间码，后面是文本
            text = ' '.join(lines[2:]).strip()
            if text:
                subtitles.append(text)
    
    return subtitles

def extract_products_from_srt(srt_file):
    """从字幕中提取产品信息"""
    subtitles = parse_srt(srt_file)
    
    products = defaultdict(lambda: {'count': 0, 'contexts': [], 'keywords': []})
    
    # 产品名称模式
    product_patterns = [
        (r'西昊\s*(M57|M91|C300|V1|V2|Z7c2|[\w]+)', '西昊'),
        (r'网易\s*(严选)?\s*([\w]+)', '网易严选'),
        (r'保友\s*(金豪[\w]*|Ergohuman[\w]*)', '保友'),
        r'(金豪[LlEe]?\s*(pro)?)',
        r'(M57|M91|C300)',
        r'(V1\s*pro?|V2\s*pro?)',
        r'(Z7c2)',
        r'(Ergomax|迩高迈思)\s*([\w]*)',
        r'(冈村)\s*([\w]*)',
        r'(赫曼米勒)\s*([\w]*)',
        r'(黑白调)\s*([\w]*)',
        r'(京东京造)\s*([\w]*)',
    ]
    
    for i, subtitle in enumerate(subtitles):
        for pattern in product_patterns:
            if isinstance(pattern, tuple):
                pattern_str, brand = pattern
            else:
                pattern_str = pattern
                brand = None
            
            matches = re.findall(pattern_str, subtitle, re.IGNORECASE)
            if matches:
                for match in matches:
                    if isinstance(match, tuple):
                        name = ''.join(match).strip()
                    else:
                        name = match
                    
                    if name and len(name) > 1:
                        products[name]['count'] += 1
                        if len(products[name]['contexts']) < 5:
                            products[name]['contexts'].append(subtitle[:100])
    
    return dict(products)

def main():
    srt_files = [
        '/Users/xiaodu/CodeBuddy/20260418205200/data/【26年4月人体工学椅推荐】【绝无恰饭】万字文案零废话！全价位人体工学椅选购建议，实拍实坐，适配各种身材与使用环境_BV1CEAJzXESc.srt',
        '/Users/xiaodu/CodeBuddy/20260418205200/data/【逆狱】【2026年4月人体工学椅推荐】【绝不恰饭】618前瞻+新品解析！上百把椅子自费购买+20多位小伙伴优中选优，大小身材详细分类，建议收藏！电竞椅，电脑椅_BV1W3QFBiEwq.srt',
    ]
    
    all_products = defaultdict(lambda: {'count': 0, 'contexts': [], 'source': set()})
    
    for sf in srt_files:
        print(f"\n分析文件: {sf.split('/')[-1][:50]}...")
        try:
            products = extract_products_from_srt(sf)
            
            for name, info in products.items():
                all_products[name]['count'] += info['count']
                all_products[name]['contexts'].extend(info['contexts'])
                all_products[name]['source'].add(sf.split('/')[-1][:30])
                
        except Exception as e:
            print(f"  错误: {e}")
    
    # 排序输出
    print("\n" + "=" * 80)
    print("字幕中出现的产品名称统计")
    print("=" * 80)
    
    sorted_products = sorted(all_products.items(), key=lambda x: -x[1]['count'])
    
    for name, info in sorted_products:
        if info['count'] >= 3:  # 只显示出现3次以上的
            print(f"\n【{name}】出现{info['count']}次")
            if info['contexts']:
                print(f"  示例: {info['contexts'][0]}...")

if __name__ == '__main__':
    main()

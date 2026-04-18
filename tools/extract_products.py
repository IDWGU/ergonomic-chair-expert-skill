#!/usr/bin/env python3
"""
从B站评论中提取产品信息，建立产品编码与真实名称的映射关系
"""

import json
import re
from collections import defaultdict

def extract_product_info(comments_file):
    """从评论文件中提取产品信息"""
    with open(comments_file, 'r', encoding='utf-8') as f:
        comments = json.load(f)
    
    # 存储产品信息：{code: {descriptions: [], contexts: []}}
    products = defaultdict(lambda: {'descs': [], 'contexts': [], 'names': []})
    
    # 提取B站商城链接中的产品编码
    product_pattern = re.compile(r'mall-8Dg9-([a-zA-Z0-9]+)')
    # 提取中文产品名称
    name_pattern = re.compile(r'([西昊|网易严选|保友|迩高迈思|冈村|赫曼米勒|黑白调|京东京造][\w\d]+[A-Z]?版?|[A-Z]\d+[A-Z]?)')
    
    for comment in comments:
        content = comment.get('content', '')
        uname = comment.get('uname', '')
        
        # 查找产品编码
        codes = product_pattern.findall(content)
        
        if codes:
            for code in codes:
                # 清理内容，提取关键描述
                desc = clean_content(content)
                products[code]['descs'].append(desc)
                products[code]['contexts'].append(f"{uname}: {desc[:100]}...")
                
                # 尝试在上下文中找产品名称
                # 常见模式："xxxhttps://b23.tv/mall-..." 或 "https://... 是xxx"
                before_match = re.search(r'(.{0,20})https://b23\.tv/mall-' + re.escape(code), content)
                after_match = re.search(re.escape(code) + r'\s*(.{0,50})', content)
                
                if before_match:
                    name_candidate = before_match.group(1).strip()
                    if name_candidate and not name_candidate.endswith('看') and len(name_candidate) > 2:
                        products[code]['names'].append(name_candidate)
    
    return dict(products)

def clean_content(content):
    """清理评论内容，去除链接和表情"""
    text = re.sub(r'https?://\S+', '', content)  # 移除链接
    text = re.sub(r'\[.*?\]', '', text)  # 移除表情
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def analyze_product_names(products):
    """分析并确定最可能的产品名称"""
    print("=" * 80)
    print("产品编码与名称映射分析")
    print("=" * 80)
    
    for code, info in sorted(products.items(), key=lambda x: -len(x[1]['descs'])):
        print(f"\n【产品编码】: {code}")
        print(f"  出现次数: {len(info['descs'])}")
        
        if info['names']:
            print(f"  可能的名称:")
            unique_names = list(set(info['names']))
            for name in unique_names[:5]:
                print(f"    - {name}")
        
        print(f"  关键描述:")
        # 合并所有描述，提取关键词
        all_descs = ' '.join(info['descs'])
        
        # 提取关键词
        keywords = []
        key_patterns = [
            r'(西昊[\w]*)',
            r'(网易[\w]*)',
            r'(保友[\w]*)',
            r'(迩高迈思[\w]*)',
            r'(M57|M91|C300|V1|V2|金豪[\w]*)',
            r'(\d+元)',
            r'(网布|海绵)',
            r'(小身材|大身材|中大身材)',
            r'(金属|尼龙)',
            r'(Wintex|Matrex)',
        ]
        
        for pattern in key_patterns:
            matches = re.findall(pattern, all_descs)
            if matches:
                keywords.extend(matches)
        
        if keywords:
            from collections import Counter
            keyword_counts = Counter(keywords)
            top_keywords = keyword_counts.most_common(5)
            print(f"    关键词: {', '.join([f'{k}({v})' for k, v in top_keywords])}")
        
        # 显示第一条完整描述作为参考
        if info['descs']:
            print(f"    示例: {info['descs'][0][:150]}...")

def main():
    comments_files = [
        '/Users/xiaodu/CodeBuddy/20260418205200/data/video1_comments.json',
        '/Users/xiaodu/CodeBuddy/20260418205200/data/video2_comments.json',
    ]
    
    all_products = {}
    
    for cf in comments_files:
        try:
            products = extract_product_info(cf)
            # 合并结果
            for code, info in products.items():
                if code not in all_products:
                    all_products[code] = {'descs': [], 'contexts': [], 'names': []}
                all_products[code]['descs'].extend(info['descs'])
                all_products[code]['contexts'].extend(info['contexts'])
                all_products[code]['names'].extend(info['names'])
        except Exception as e:
            print(f"处理文件 {cf} 时出错: {e}")
    
    analyze_product_names(all_products)
    
    # 输出JSON格式供后续使用
    output_file = '/Users/xiaodu/CodeBuddy/20260418205200/data/product_mapping.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_products, f, ensure_ascii=False, indent=2)
    print(f"\n\n完整数据已保存到: {output_file}")

if __name__ == '__main__':
    main()

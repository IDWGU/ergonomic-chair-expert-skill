#!/usr/bin/env python3
"""
人体工学椅专家Skill使用示例

展示如何在Skill中集成知识库搜索功能。

主要调用方式：
1. 直接调用chair_recommender.py中的函数
2. 通过HTTP API调用（如果Skill需要远程服务）
3. 作为本地模块调用（推荐）

本示例展示第3种方式，作为本地模块直接调用。
"""

import sys
import os

# 确保可以导入chair_recommender模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chair_recommender import (
    recommend_chair,  # 最简化的单函数接口
    get_recommendation,  # 标准推荐接口
    get_product_detail,  # 产品详情接口
    compare_products,  # 产品对比接口
    get_recommendation_by_budget,  # 预算推荐接口
    format_recommendation_output,  # 格式化输出
    format_product_detail,  # 格式化产品详情
    get_knowledge_stats  # 获取知识库统计
)

def example_1_simple_recommendation():
    """示例1: 最简单的推荐方式 - 适合快速集成"""
    print("=" * 60)
    print("示例1: 最简单的推荐方式")
    print("=" * 60)
    
    # 用户查询
    user_query = "我身高175cm，体重70kg，预算800元，主要用来办公"
    
    # 调用推荐函数（最简化接口）
    result_text = recommend_chair(user_query, detail_level="brief")
    
    print(f"用户查询: {user_query}")
    print("\n推荐结果:")
    print(result_text)
    
    return result_text

def example_2_advanced_recommendation():
    """示例2: 高级推荐方式 - 获取结构化数据"""
    print("\n" + "=" * 60)
    print("示例2: 高级推荐方式（结构化数据）")
    print("=" * 60)
    
    # 用户查询
    user_query = "180cm 85kg 1200元 打游戏需要透气网布"
    
    # 获取结构化推荐结果
    results = get_recommendation(user_query, limit=3)
    
    print(f"用户查询: {user_query}")
    print(f"找到 {len(results)} 个推荐产品")
    
    # 自定义处理推荐结果
    for i, product in enumerate(results, 1):
        print(f"\n{i}. {product['name']} ({product['match_score']:.1f}分)")
        print(f"   价格: {product['price_range']}")
        print(f"   适合身高: {product.get('height_range', '未指定')}")
        print(f"   推荐理由: {product.get('recommendation_reason', '')}")
        
        # 显示关键特点
        if product.get('key_features'):
            print(f"   关键特点: {', '.join(product['key_features'][:2])}")
    
    # 也可以使用内置的格式化函数
    print("\n" + "-" * 40)
    print("使用内置格式化输出:")
    print("-" * 40)
    formatted_output = format_recommendation_output(results, include_details=True)
    print(formatted_output[:300] + "..." if len(formatted_output) > 300 else formatted_output)

def example_3_product_detail():
    """示例3: 获取产品详细信息"""
    print("\n" + "=" * 60)
    print("示例3: 获取产品详细信息")
    print("=" * 60)
    
    # 查询产品详情
    product_name = "永艺 乐学派 Plus版"
    product_detail = get_product_detail(product_name)
    
    if product_detail:
        print(f"查询产品: {product_name}")
        
        # 使用内置格式化函数
        formatted_detail = format_product_detail(product_detail)
        print("\n产品详情:")
        print(formatted_detail)
    else:
        print(f"未找到产品: {product_name}")
        
        # 尝试模糊搜索
        print("尝试模糊搜索...")
        results = get_recommendation(product_name, limit=2)
        if results:
            print(f"找到相关产品:")
            for product in results:
                print(f"  - {product['name']}")

def example_4_budget_recommendation():
    """示例4: 根据预算推荐"""
    print("\n" + "=" * 60)
    print("示例4: 根据预算推荐")
    print("=" * 60)
    
    # 场景1: 明确预算和场景
    budget = 600
    scene = "办公"
    
    print(f"预算: {budget}元, 场景: {scene}")
    results = get_recommendation_by_budget(budget, scene, limit=3)
    
    for i, product in enumerate(results, 1):
        print(f"{i}. {product['name']} - {product['price_range']}")
    
    # 场景2: 只指定预算
    print(f"\n仅预算: {budget}元 (不限场景)")
    results = get_recommendation_by_budget(budget, limit=3)
    
    for i, product in enumerate(results, 1):
        print(f"{i}. {product['name']} - {product['price_range']}")

def example_5_product_comparison():
    """示例5: 产品对比"""
    print("\n" + "=" * 60)
    print("示例5: 产品对比")
    print("=" * 60)
    
    # 需要对比的产品列表
    products_to_compare = [
        "永艺 乐学派 Plus版",
        "黑白调 P2带",
        "行临 C700"
    ]
    
    print(f"对比产品: {', '.join(products_to_compare)}")
    
    # 获取产品信息
    products = compare_products(products_to_compare)
    
    if products:
        print(f"\n成功获取 {len(products)} 个产品信息")
        
        # 创建对比表格
        print("\n对比表格:")
        print("-" * 80)
        print(f"{'产品名称':<20} {'价格':<15} {'适合身高':<15} {'关键特点'}")
        print("-" * 80)
        
        for product in products:
            name = product['name'][:18] + ".." if len(product['name']) > 18 else product['name']
            price = product.get('price_range', '未知')[:12]
            height_range = product.get('height_range', '未知')[:12]
            
            # 获取第一个关键特点
            features = product.get('features', [])
            first_feature = features[0][:20] + "..." if features and len(features[0]) > 20 else (features[0] if features else "")
            
            print(f"{name:<20} {price:<15} {height_range:<15} {first_feature}")
        
        print("-" * 80)
    else:
        print("未找到足够的产品进行对比")

def example_6_knowledge_base_stats():
    """示例6: 获取知识库统计信息"""
    print("\n" + "=" * 60)
    print("示例6: 知识库统计信息")
    print("=" * 60)
    
    stats = get_knowledge_stats()
    
    print("知识库统计:")
    print(f"  产品总数: {stats['total_products']}")
    print(f"  品牌数量: {stats['brands_count']}")
    print(f"  价格分类: {', '.join(stats['price_categories'])}")
    print(f"  可用场景: {', '.join(stats['scenes_available'])}")

def example_7_integration_with_skill_logic():
    """示例7: 与Skill逻辑集成"""
    print("\n" + "=" * 60)
    print("示例7: 与Skill逻辑集成（完整示例）")
    print("=" * 60)
    
    # 模拟Skill处理流程
    def skill_process_user_request(user_message):
        """Skill处理用户请求的完整流程"""
        
        print(f"用户消息: {user_message}")
        
        # 判断请求类型
        if "推荐" in user_message or "买" in user_message or "选" in user_message:
            # 推荐类请求
            print("检测到推荐类请求")
            result = recommend_chair(user_message, detail_level="detail")
            return result
            
        elif "详情" in user_message or "信息" in user_message or "介绍" in user_message:
            # 详情类请求 - 提取产品名称
            # 简单提取：假设用户说了"XX的详情"
            product_name = user_message.replace("详情", "").replace("信息", "").replace("介绍", "").strip()
            product_name = product_name.replace("的", "").strip()
            
            if product_name:
                print(f"检测到详情类请求，产品: {product_name}")
                product_detail = get_product_detail(product_name)
                if product_detail:
                    return format_product_detail(product_detail)
                else:
                    return f"未找到产品'{product_name}'的详细信息，请确认产品名称是否正确。"
            else:
                return "请告诉我您想了解哪个产品的详细信息。"
                
        elif "对比" in user_message or "比较" in user_message:
            # 对比类请求
            print("检测到对比类请求")
            # 这里可以添加更智能的产品名称提取逻辑
            return "产品对比功能需要您提供具体要对比的产品名称。例如：'对比永艺乐学派和黑白调P2带'"
            
        elif "预算" in user_message or "多少钱" in user_message:
            # 预算类请求
            print("检测到预算类请求")
            # 提取预算数字
            import re
            budget_match = re.search(r'(\d+)\s*元', user_message)
            if budget_match:
                budget = int(budget_match.group(1))
                scene = "办公" if "办公" in user_message else ("游戏" if "游戏" in user_message else None)
                results = get_recommendation_by_budget(budget, scene, limit=3)
                return format_recommendation_output(results, include_details=True)
            else:
                return "请告诉我您的具体预算金额，例如：'预算1000元买什么椅子好'"
                
        else:
            # 未知请求类型，尝试作为推荐处理
            print("未知请求类型，尝试作为推荐处理")
            try:
                result = recommend_chair(user_message, detail_level="brief")
                return result
            except Exception as e:
                return f"抱歉，我无法处理您的请求。错误: {str(e)}"
    
    # 测试不同用户请求
    test_cases = [
        "推荐一款适合180cm 80kg的椅子，预算1000元，打游戏用",
        "永艺乐学派的详情",
        "预算800元买什么办公椅好",
        "我不确定买什么椅子，身高175，体重70"
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n测试用例{i}: {test_case}")
        print("-" * 40)
        response = skill_process_user_request(test_case)
        print(f"Skill回复:\n{response[:200]}..." if len(response) > 200 else f"Skill回复:\n{response}")
        print("-" * 40)

def main():
    """运行所有示例"""
    print("人体工学椅专家Skill集成示例")
    print("=" * 60)
    
    # 运行示例1-6
    example_1_simple_recommendation()
    example_2_advanced_recommendation()
    example_3_product_detail()
    example_4_budget_recommendation()
    example_5_product_comparison()
    example_6_knowledge_base_stats()
    
    # 示例7比较长，可以选择性运行
    run_example_7 = input("\n是否运行完整Skill集成示例? (y/n): ").strip().lower()
    if run_example_7 == 'y':
        example_7_integration_with_skill_logic()
    
    print("\n" + "=" * 60)
    print("所有示例运行完成!")
    print("=" * 60)
    
    # 使用说明
    print("\n📚 使用说明:")
    print("1. 在Skill中导入chair_recommender模块")
    print("2. 使用recommend_chair()进行简单推荐")
    print("3. 使用get_recommendation()获取结构化数据")
    print("4. 使用format_recommendation_output()格式化输出")
    print("5. 更多高级功能请参考函数文档")
    
    print("\n💡 快速开始代码:")
    quick_start_code = '''
# 最简单的Skill集成代码
import sys
sys.path.append("/path/to/tools")  # 添加工具目录到路径

from chair_recommender import recommend_chair

def handle_user_query(user_message):
    """处理用户查询的Skill函数"""
    # 调用推荐器
    result = recommend_chair(user_message, detail_level="detail")
    return result

# 使用示例
response = handle_user_query("180cm 80kg 1000元 游戏")
print(response)
'''
    print(quick_start_code)

if __name__ == "__main__":
    main()

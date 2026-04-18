#!/usr/bin/env python3
"""
人体工学椅知识库搜索功能测试
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from tools.search_chair_knowledge import ChairKnowledgeSearch
    from tools.chair_recommender import recommend_chair, get_recommendation
    print("✅ 模块导入成功")
except ImportError as e:
    print(f"❌ 模块导入失败: {e}")
    print("当前目录:", os.path.dirname(os.path.abspath(__file__)))
    print("Python路径:", sys.path)
    sys.exit(1)

def test_basic_search():
    """测试基本搜索功能"""
    print("\n" + "="*60)
    print("测试1: 基本搜索功能")
    print("="*60)
    
    try:
        searcher = ChairKnowledgeSearch()
        print("✅ 知识库加载成功")
        
        # 获取统计信息
        stats = searcher.get_statistics()
        print(f"📊 知识库统计:")
        print(f"   产品总数: {stats['total_products']}")
        print(f"   品牌数量: {stats['brands_count']}")
        
        return True
    except Exception as e:
        print(f"❌ 知识库加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fuzzy_search():
    """测试模糊搜索"""
    print("\n" + "="*60)
    print("测试2: 模糊搜索")
    print("="*60)
    
    try:
        searcher = ChairKnowledgeSearch()
        
        # 测试查询
        test_queries = [
            "180cm 80kg 1000元 游戏",
            "165cm 50kg 500元 办公",
            "大身材 2000元 强支撑"
        ]
        
        for query in test_queries:
            print(f"\n🔍 查询: {query}")
            results = searcher.fuzzy_search(query, limit=2)
            print(f"   找到 {len(results)} 个结果")
            for i, result in enumerate(results):
                print(f"   {i+1}. {result['name']} ({result.get('match_score', 0):.1f}分)")
        
        return True
    except Exception as e:
        print(f"❌ 模糊搜索失败: {e}")
        return False

def test_recommender():
    """测试推荐器接口"""
    print("\n" + "="*60)
    print("测试3: 推荐器接口")
    print("="*60)
    
    try:
        # 测试简单推荐接口
        test_query = "175cm 70kg 800元 办公学习"
        print(f"🔍 测试查询: {test_query}")
        
        result = recommend_chair(test_query, detail_level="brief")
        print("✅ 推荐器调用成功")
        print(f"\n推荐结果预览:")
        print(result[:300] + "..." if len(result) > 300 else result)
        
        return True
    except Exception as e:
        print(f"❌ 推荐器调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_product_detail():
    """测试产品详情功能"""
    print("\n" + "="*60)
    print("测试4: 产品详情功能")
    print("="*60)
    
    try:
        from tools.chair_recommender import get_product_detail, format_product_detail
        
        test_products = [
            "永艺 乐学派 Plus版",
            "黑白调 P2带",
            "行临 C700"
        ]
        
        for product_name in test_products:
            print(f"\n🔍 查询产品: {product_name}")
            product = get_product_detail(product_name)
            if product:
                print(f"✅ 找到产品: {product['name']}")
                print(f"   品牌: {product.get('brand', '未知')}")
                print(f"   价格: {product.get('price_range', '未知')}")
            else:
                print(f"⚠️  未找到产品: {product_name}")
        
        return True
    except Exception as e:
        print(f"❌ 产品详情查询失败: {e}")
        return False

def test_budget_recommendation():
    """测试预算推荐"""
    print("\n" + "="*60)
    print("测试5: 预算推荐")
    print("="*60)
    
    try:
        from tools.chair_recommender import get_recommendation_by_budget
        
        test_cases = [
            (500, "办公"),
            (800, "游戏"),
            (1000, None)
        ]
        
        for budget, scene in test_cases:
            scene_text = scene if scene else "不限场景"
            print(f"\n💰 预算: {budget}元, 场景: {scene_text}")
            results = get_recommendation_by_budget(budget, scene, limit=2)
            print(f"   找到 {len(results)} 个推荐")
            for i, result in enumerate(results):
                print(f"   {i+1}. {result['name']} - {result.get('price_range', '未知')}")
        
        return True
    except Exception as e:
        print(f"❌ 预算推荐失败: {e}")
        return False

def main():
    """运行所有测试"""
    print("🧪 人体工学椅知识库搜索功能测试")
    print("="*60)
    
    tests = [
        ("基本搜索", test_basic_search),
        ("模糊搜索", test_fuzzy_search),
        ("推荐器接口", test_recommender),
        ("产品详情", test_product_detail),
        ("预算推荐", test_budget_recommendation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n▶️ 开始测试: {test_name}")
        success = test_func()
        if success:
            print(f"✅ {test_name} 测试通过")
            passed += 1
        else:
            print(f"❌ {test_name} 测试失败")
    
    print("\n" + "="*60)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过! 知识库搜索功能正常。")
        
        # 显示使用提示
        print("\n📚 使用提示:")
        print("1. 在Skill中导入: from chair_recommender import recommend_chair")
        print("2. 简单调用: result = recommend_chair('180cm 80kg 1000元 游戏')")
        print("3. 详细调用: 参考example_skill_usage.py")
    else:
        print("⚠️  部分测试失败，请检查错误信息。")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

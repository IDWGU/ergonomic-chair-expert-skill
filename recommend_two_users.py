#!/usr/bin/env python3
"""
为两个用户推荐人体工学椅
"""
import sys
import os

# 添加工具目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'tools'))

from chair_recommender import get_recommendation, format_recommendation_output

def recommend_for_user(user_id, height, weight, budget, scene, description):
    """为单个用户推荐"""
    print(f"\n{'='*60}")
    print(f"用户{user_id}推荐：{description}")
    print(f"{'='*60}")
    
    # 构建查询字符串
    query = f"身高{height}cm 体重{weight}kg 预算{budget}元 {scene}"
    print(f"查询: {query}")
    
    # 获取推荐结果
    results = get_recommendation(query, limit=3)
    
    if not results:
        print("未找到匹配的产品")
        return None
    
    # 输出推荐结果
    formatted = format_recommendation_output(results, include_details=True)
    print(formatted)
    
    return results

def main():
    print("人体工学椅推荐 - 双用户分析")
    print("=" * 60)
    
    # 用户1: 身高178，体重80，预算2000，游戏办公
    user1_results = recommend_for_user(
        user_id=1,
        height=178,
        weight=80,
        budget=2000,
        scene="游戏办公",
        description="身高178cm，体重80kg，预算2000元，游戏办公用"
    )
    
    # 用户2: 身高165，体重70，预算2000，办公
    user2_results = recommend_for_user(
        user_id=2,
        height=165,
        weight=70,
        budget=2000,
        scene="办公",
        description="身高165cm，体重70kg，预算2000元，办公用"
    )
    
    # 对比分析
    print(f"\n{'='*60}")
    print("对比分析与选购建议")
    print(f"{'='*60}")
    
    if user1_results and user2_results:
        print("\n用户1（178cm/80kg/游戏办公）：")
        print("  特点：中大身材，游戏办公双需求")
        print("  核心需求：透气网布（游戏散热）、腰靠支撑（久坐）、头枕舒适")
        print("  推荐方向：1500-2500元价位，兼具游戏和办公特性的产品")
        
        print("\n用户2（165cm/70kg/办公）：")
        print("  特点：中小身材，纯办公需求")
        print("  核心需求：腰部支撑、坐深合适、透气性好")
        print("  推荐方向：1500-2500元价位，办公专精的产品")
        
        print("\n💡 选购建议：")
        print("1. 两个用户预算都在2000元左右，属于中高端预算区间")
        print("2. 用户1需要兼顾游戏和办公，建议选择功能全面的产品")
        print("3. 用户2主要办公，可以更专注于腰背支撑和舒适度")
        print("4. 有条件务必试坐，特别是身高165cm的用户需要注意坐深")
        print("5. 618/双11期间购买通常有较大优惠")

if __name__ == "__main__":
    main()
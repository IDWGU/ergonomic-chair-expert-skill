#!/usr/bin/env python3
"""
人体工学椅推荐器 - Skill调用接口

这是一个简化的接口，专为人体工学椅专家Skill设计。
提供简单的函数调用方式，无需了解内部实现细节。

主要功能：
1. 智能推荐：根据自然语言查询推荐椅子
2. 产品详情：获取特定产品的详细信息
3. 产品对比：比较多个产品
4. 预算推荐：根据预算推荐产品

使用示例：
```python
from chair_recommender import get_recommendation, get_product_detail

# 1. 智能推荐
results = get_recommendation("我身高180cm，体重80kg，预算1000元，主要用来打游戏")

# 2. 获取产品详情
product = get_product_detail("永艺 乐学派 Plus版")

# 3. 按预算推荐
results = get_recommendation_by_budget(800, "办公")
```

注意：首次调用会加载知识库，可能需要几秒钟时间。
"""

import sys
import os
from typing import List, Dict, Any, Optional

# 添加当前目录到Python路径，确保可以导入search_chair_knowledge
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from search_chair_knowledge import ChairKnowledgeSearch

# 全局搜索器实例（延迟初始化）
_search_engine = None

def _get_search_engine():
    """获取或初始化搜索引擎（单例模式）"""
    global _search_engine
    if _search_engine is None:
        print("正在初始化人体工学椅知识库搜索引擎...")
        _search_engine = ChairKnowledgeSearch()
        print("知识库搜索引擎初始化完成")
    return _search_engine

def get_recommendation(query: str, limit: int = 3) -> List[Dict[str, Any]]:
    """
    智能推荐 - 根据自然语言查询推荐人体工学椅
    
    Args:
        query: 自然语言查询，如：
               "我身高180cm，体重80kg，预算1000元，主要用来打游戏"
               "165cm，50kg，预算500元，办公用"
               "大身材用户，预算1500元，需要强支撑"
        limit: 返回推荐数量，默认3个
        
    Returns:
        推荐产品列表，每个产品包含：
        - name: 产品名称
        - brand: 品牌
        - price_range: 价格区间
        - match_score: 匹配度(0-100)
        - height_range: 适合身高范围
        - key_features: 关键特点（前3个）
        - recommendation_reason: 推荐理由
        
    Example:
        >>> results = get_recommendation("180cm 80kg 1000元 游戏")
        >>> for product in results:
        >>>     print(f"{product['name']} - 匹配度{product['match_score']}分")
    """
    searcher = _get_search_engine()
    
    # 执行模糊搜索
    results = searcher.fuzzy_search(query, limit=limit)
    
    # 为每个结果添加推荐理由
    for result in results:
        result['recommendation_reason'] = _generate_recommendation_reason(result, query)
        
        # 提取关键特点（取前3个）
        features = result.get('features', [])
        result['key_features'] = features[:3] if features else []
        
        # 格式化身高范围
        height_min = result.get('height_min')
        height_max = result.get('height_max')
        if height_min and height_max:
            result['height_range'] = f"{height_min}-{height_max}cm"
        elif height_min:
            result['height_range'] = f"{height_min}cm以上"
        elif height_max:
            result['height_range'] = f"{height_max}cm以下"
        else:
            result['height_range'] = "未指定"
    
    return results

def get_product_detail(product_name: str) -> Optional[Dict[str, Any]]:
    """
    获取产品的详细信息
    
    Args:
        product_name: 产品名称或部分名称
        
    Returns:
        产品详细信息，包含所有字段
        如果未找到返回None
        
    Example:
        >>> product = get_product_detail("永艺 乐学派 Plus版")
        >>> print(f"产品: {product['name']}")
        >>> print(f"价格: {product['price_range']}")
        >>> print(f"优点: {', '.join(product['advantages'][:3])}")
    """
    searcher = _get_search_engine()
    return searcher.get_product_detail(product_name)

def compare_products(product_names: List[str]) -> List[Dict[str, Any]]:
    """
    比较多个产品
    
    Args:
        product_names: 产品名称列表
        
    Returns:
        产品对比列表，便于横向比较
        
    Example:
        >>> products = compare_products(["永艺 乐学派 Plus版", "黑白调 P2带", "行临 C700"])
        >>> # 可以用于生成对比表格
    """
    searcher = _get_search_engine()
    return searcher.compare_products(product_names)

def get_recommendation_by_budget(budget: int, scene: Optional[str] = None, 
                                limit: int = 3) -> List[Dict[str, Any]]:
    """
    根据预算推荐产品
    
    Args:
        budget: 预算金额(元)
        scene: 使用场景（可选：游戏/办公/学习/午休等）
        limit: 返回推荐数量
        
    Returns:
        推荐产品列表
        
    Example:
        >>> # 700元预算，办公用
        >>> results = get_recommendation_by_budget(700, "办公")
        >>> # 500元预算，不限场景
        >>> results = get_recommendation_by_budget(500)
    """
    searcher = _get_search_engine()
    results = searcher.get_recommendation_by_budget(budget, scene)
    
    # 添加推荐理由
    for result in results:
        scene_text = f"{scene}场景" if scene else "通用场景"
        result['recommendation_reason'] = (
            f"根据您的{scene_text}{budget}元预算推荐，"
            f"此产品价格{result['price_range']}在预算范围内"
        )
    
    return results[:limit]

def filter_products(category: Optional[str] = None, scene: Optional[str] = None,
                   brand: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
    """
    按条件筛选产品
    
    Args:
        category: 价格分类（300-500元/500-800元/800-1000元/1000元以上）
        scene: 使用场景
        brand: 品牌
        limit: 返回数量
        
    Returns:
        筛选后的产品列表
    """
    searcher = _get_search_engine()
    return searcher.filter_by_category(category, scene, brand, limit)

def get_knowledge_stats() -> Dict[str, Any]:
    """
    获取知识库统计信息
    
    Returns:
        统计信息字典
    """
    searcher = _get_search_engine()
    return searcher.get_statistics()

def _generate_recommendation_reason(product: Dict[str, Any], query: str) -> str:
    """生成推荐理由"""
    reasons = []
    
    # 检查匹配度
    match_score = product.get('match_score', 0)
    if match_score > 80:
        reasons.append("高度匹配您的需求")
    elif match_score > 60:
        reasons.append("较好匹配您的需求")
    else:
        reasons.append("基本匹配您的需求")
    
    # 价格因素
    price_range = product.get('price_range', '')
    if price_range and ("元" in price_range):
        reasons.append(f"价格{price_range}适中")
    
    # 适用身高
    height_min = product.get('height_min')
    height_max = product.get('height_max')
    if height_min and height_max:
        reasons.append(f"适合{height_min}-{height_max}cm身高")
    elif height_min:
        reasons.append(f"适合{height_min}cm以上身高")
    elif height_max:
        reasons.append(f"适合{height_max}cm以下身高")
    
    # 核心特点
    features = product.get('features', [])
    if features:
        # 取第一个特点作为推荐理由
        first_feature = features[0].replace('- ✅', '').strip()
        if len(first_feature) < 30:  # 避免过长的特点
            reasons.append(f"具有{first_feature}特点")
    
    # 场景匹配
    if "游戏" in query or "电竞" in query:
        if any("游戏" in str(scene) or "电竞" in str(scene) for scene in product.get('scene', [])):
            reasons.append("适合游戏/电竞场景")
    
    if "办公" in query:
        if any("办公" in str(scene) for scene in product.get('scene', [])):
            reasons.append("适合办公场景")
    
    return "，" .join(reasons)

def format_recommendation_output(results: List[Dict[str, Any]], 
                                include_details: bool = False) -> str:
    """
    格式化推荐结果输出（适用于Skill返回给用户）
    
    Args:
        results: 推荐结果列表
        include_details: 是否包含详细信息
        
    Returns:
        格式化后的文本字符串
    """
    if not results:
        return "未找到匹配的产品，请调整查询条件后重试。"
    
    output_lines = []
    output_lines.append(f"为您找到 {len(results)} 个推荐产品：")
    output_lines.append("")
    
    for i, product in enumerate(results, 1):
        output_lines.append(f"{i}. **{product['name']}**")
        output_lines.append(f"   - 匹配度：{product['match_score']:.1f}分")
        output_lines.append(f"   - 价格：{product.get('price_range', '未指定')}")
        output_lines.append(f"   - 适合身高：{product.get('height_range', '未指定')}")
        output_lines.append(f"   - 推荐理由：{product.get('recommendation_reason', '')}")
        
        if include_details and product.get('key_features'):
            output_lines.append(f"   - 关键特点：")
            for feature in product['key_features']:
                output_lines.append(f"     • {feature}")
        
        output_lines.append("")
    
    # 添加使用建议
    output_lines.append("💡 **选购建议**：")
    output_lines.append("1. 有条件请务必试坐后再购买")
    output_lines.append("2. 关注产品是否支持无理由退货")
    output_lines.append("3. 618/双11期间购买通常有较大优惠")
    output_lines.append("4. 注意查看产品的保修期限（通常3-5年）")
    
    return "\n".join(output_lines)

def format_product_detail(product: Dict[str, Any]) -> str:
    """格式化产品详情输出"""
    if not product:
        return "未找到该产品信息。"
    
    output_lines = []
    output_lines.append(f"## {product['name']}")
    output_lines.append("")
    
    # 基本信息
    output_lines.append("### 📋 基本信息")
    output_lines.append(f"- **品牌**：{product.get('brand', '未指定')}")
    output_lines.append(f"- **价格**：{product.get('price_range', '未指定')}")
    
    if product.get('height_min') or product.get('height_max'):
        height_range = product.get('height_range', '未指定')
        output_lines.append(f"- **适合身高**：{height_range}")
    
    if product.get('weight_min') or product.get('weight_max'):
        weight_min = product.get('weight_min', '')
        weight_max = product.get('weight_max', '')
        if weight_min and weight_max:
            output_lines.append(f"- **适合体重**：{weight_min}-{weight_max}kg")
        elif weight_min:
            output_lines.append(f"- **适合体重**：{weight_min}kg以上")
        elif weight_max:
            output_lines.append(f"- **适合体重**：{weight_max}kg以下")
    
    # 特点
    if product.get('features'):
        output_lines.append("")
        output_lines.append("### ✨ 核心特点")
        for feature in product.get('features', [])[:5]:  # 最多显示5个
            cleaned_feature = feature.replace('- ✅', '').strip()
            output_lines.append(f"- {cleaned_feature}")
    
    # 优点
    if product.get('advantages'):
        output_lines.append("")
        output_lines.append("### ✅ 优点")
        for advantage in product.get('advantages', [])[:5]:
            cleaned_advantage = advantage.replace('- ✅', '').strip()
            output_lines.append(f"- {cleaned_advantage}")
    
    # 缺点
    if product.get('disadvantages'):
        output_lines.append("")
        output_lines.append("### ❌ 需要注意")
        for disadvantage in product.get('disadvantages', [])[:5]:
            cleaned_disadvantage = disadvantage.replace('- ❌', '').strip()
            output_lines.append(f"- {cleaned_disadvantage}")
    
    # 适用场景
    if product.get('scene'):
        output_lines.append("")
        output_lines.append("### 🎯 适用场景")
        for scene in product.get('scene', []):
            output_lines.append(f"- {scene}")
    
    # 选购建议
    output_lines.append("")
    output_lines.append("### 💡 选购建议")
    
    match_score = product.get('match_score', 0)
    if match_score > 80:
        output_lines.append("此产品与常见需求高度匹配，是性价比较高的选择。")
    elif match_score > 60:
        output_lines.append("此产品基本满足常见需求，可以考虑。")
    else:
        output_lines.append("此产品可能不完全匹配您的需求，建议仔细对比。")
    
    output_lines.append("")
    output_lines.append("> 提示：人体工学椅非常依赖个人体验，有条件请务必试坐后再决定购买。")
    
    return "\n".join(output_lines)

# 简化的单函数接口（适用于简单Skill）
def recommend_chair(query: str, detail_level: str = "brief") -> str:
    """
    单函数推荐接口 - 最简化的调用方式
    
    Args:
        query: 用户查询文本
        detail_level: 输出详细程度 ("brief"简要 / "detail"详细)
        
    Returns:
        格式化后的推荐结果文本
        
    Example:
        >>> result = recommend_chair("180cm 80kg 1000元 游戏")
        >>> print(result)
    """
    results = get_recommendation(query, limit=3)
    
    if detail_level == "detail":
        # 详细输出，包含每个产品的详细信息
        output = format_recommendation_output(results, include_details=True)
    else:
        # 简要输出
        output = format_recommendation_output(results, include_details=False)
    
    return output


if __name__ == "__main__":
    """命令行测试"""
    print("人体工学椅推荐器 - 测试")
    print("=" * 50)
    
    # 测试1: 简单推荐
    print("\n测试1: 简单推荐")
    print("查询: '180cm 80kg 1000元 打游戏'")
    results = get_recommendation("180cm 80kg 1000元 打游戏", limit=2)
    print(f"找到 {len(results)} 个推荐")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result['name']} ({result['match_score']:.1f}分)")
    
    # 测试2: 获取产品详情
    print("\n测试2: 获取产品详情")
    product = get_product_detail("永艺 乐学派 Plus版")
    if product:
        print(f"产品: {product['name']}")
        print(f"品牌: {product['brand']}")
        print(f"价格: {product['price_range']}")
    else:
        print("未找到产品")
    
    # 测试3: 按预算推荐
    print("\n测试3: 按预算推荐")
    results = get_recommendation_by_budget(700, "办公", limit=2)
    print(f"700元预算办公推荐: {len(results)} 个")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result['name']}")
    
    # 测试4: 使用简化的单函数接口
    print("\n测试4: 简化接口")
    output = recommend_chair("165cm 50kg 500元 学习", detail_level="brief")
    print("简化接口输出:")
    print(output[:200] + "..." if len(output) > 200 else output)

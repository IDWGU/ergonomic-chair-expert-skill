# 人体工学椅专家Skill知识库集成指南

本文档介绍如何将人体工学椅专业知识库集成到您的Skill中，实现智能推荐和模糊搜索功能。

## 📁 文件结构

```
项目根目录/
├── ergonomic_chair_knowledge_base.md      # 人体工学椅知识库（核心数据）
├── tools/
│   ├── search_chair_knowledge.py         # 搜索引擎核心模块
│   ├── chair_recommender.py              # Skill调用接口（推荐使用）
│   ├── example_skill_usage.py            # Skill集成示例
│   └── extract_products.py               # 产品提取工具（开发用）
├── test_chair_search.py                  # 功能测试脚本
└── README_SKILL_INTEGRATION.md          # 本文档
```

## 🚀 快速开始

### 方法1：最简单的集成（推荐）

```python
# 在Skill中添加以下代码
import sys
sys.path.append("/path/to/tools")  # 添加工具目录到Python路径

from chair_recommender import recommend_chair

def handle_user_query(user_message):
    """处理用户查询的Skill函数"""
    # 调用推荐器
    result = recommend_chair(user_message, detail_level="detail")
    return result

# 使用示例
response = handle_user_query("180cm 80kg 1000元预算 主要用来打游戏")
print(response)
```

### 方法2：获取结构化数据

```python
from chair_recommender import get_recommendation, format_recommendation_output

# 获取结构化推荐结果
results = get_recommendation("165cm 50kg 500元 办公学习", limit=3)

# 自定义处理
for product in results:
    print(f"产品: {product['name']}")
    print(f"匹配度: {product['match_score']}分")
    print(f"价格: {product['price_range']}")
    print(f"推荐理由: {product['recommendation_reason']}")

# 或使用内置格式化
formatted_output = format_recommendation_output(results, include_details=True)
print(formatted_output)
```

## 🔧 核心功能API

### 1. 智能推荐
```python
from chair_recommender import get_recommendation

# 根据自然语言查询推荐
results = get_recommendation(
    query="身高180cm体重80kg预算1000元主要打游戏用",
    limit=3  # 返回结果数量
)

# 返回数据结构：
# [
#   {
#     'name': '产品名称',
#     'brand': '品牌',
#     'price_range': '价格区间',
#     'match_score': 85.5,  # 匹配度(0-100)
#     'height_range': '165-180cm',
#     'key_features': ['特点1', '特点2', '特点3'],
#     'recommendation_reason': '推荐理由文本',
#     'features': [...],  # 完整特点列表
#     'advantages': [...],  # 优点列表
#     'disadvantages': [...]  # 缺点列表
#   },
#   ...
# ]
```

### 2. 产品详情
```python
from chair_recommender import get_product_detail, format_product_detail

# 获取产品详细信息
product = get_product_detail("永艺 乐学派 Plus版")

if product:
    # 直接访问字段
    print(f"产品: {product['name']}")
    print(f"品牌: {product['brand']}")
    print(f"价格: {product['price_range']}")
    
    # 或使用格式化输出
    formatted = format_product_detail(product)
    print(formatted)
```

### 3. 预算推荐
```python
from chair_recommender import get_recommendation_by_budget

# 根据预算推荐产品
results = get_recommendation_by_budget(
    budget=800,       # 预算金额（元）
    scene="办公",     # 使用场景（可选：游戏/办公/学习/午休等）
    limit=3           # 返回结果数量
)
```

### 4. 产品对比
```python
from chair_recommender import compare_products

# 对比多个产品
products = compare_products([
    "永艺 乐学派 Plus版",
    "黑白调 P2带",
    "行临 C700"
])

# 创建对比表格
for product in products:
    print(f"{product['name']}: {product['price_range']}")
```

### 5. 分类筛选
```python
from chair_recommender import filter_products

# 按条件筛选产品
results = filter_products(
    category="500-800元",  # 价格分类
    scene="游戏",          # 使用场景
    brand="永艺",          # 品牌（可选）
    limit=10               # 返回数量
)
```

## 💡 支持的查询格式

知识库搜索支持多种自然语言查询格式：

### 身高体重预算格式
- "180cm 80kg 1000元"
- "身高180体重80预算1000"
- "175cm，70kg，800块钱"

### 场景描述
- "打游戏用"
- "办公学习"
- "午休躺平"
- "久坐办公"

### 特殊需求
- "小身材专用"
- "大身材强支撑"
- "腰疼需要好支撑"
- "透气网布材质"

### 组合查询
- "180cm 80kg 1000元 打游戏 需要透气网布"
- "165cm 50kg 500元 办公学习 小身材"
- "预算800元 午休用 要能躺平"

## 🎯 实际Skill集成示例

### 示例1：简单的问答Skill
```python
import sys
sys.path.append("/path/to/tools")
from chair_recommender import recommend_chair

class ErgonomicChairSkill:
    def __init__(self):
        self.name = "人体工学椅专家"
    
    def process(self, user_input):
        """处理用户输入"""
        # 检测是否与椅子相关
        chair_keywords = ["椅子", "工学椅", "办公椅", "电竞椅", "腰疼", "久坐"]
        if any(keyword in user_input for keyword in chair_keywords):
            # 调用知识库推荐
            return recommend_chair(user_input, detail_level="detail")
        else:
            return "我是人体工学椅专家，请问您需要椅子推荐吗？"
```

### 示例2：带上下文的多轮对话Skill
```python
from chair_recommender import get_recommendation, format_recommendation_output

class ChairAdvisorSkill:
    def __init__(self):
        self.context = {}  # 存储用户上下文
        
    def extract_parameters(self, user_input):
        """从用户输入中提取参数"""
        # 这里可以集成更复杂的NLP处理
        params = {
            'height': None,
            'weight': None, 
            'budget': None,
            'scene': None
        }
        # 简单的关键词提取逻辑
        # ... 实现参数提取逻辑
        return params
    
    def recommend(self, user_input):
        """生成推荐"""
        # 提取参数
        params = self.extract_parameters(user_input)
        
        # 构建查询字符串
        query_parts = []
        if params['height']:
            query_parts.append(f"{params['height']}cm")
        if params['weight']:
            query_parts.append(f"{params['weight']}kg")
        if params['budget']:
            query_parts.append(f"{params['budget']}元")
        if params['scene']:
            query_parts.append(params['scene'])
        if user_input:  # 保留原始查询中的其他信息
            query_parts.append(user_input)
            
        query = " ".join(query_parts)
        
        # 获取推荐
        results = get_recommendation(query, limit=3)
        
        # 格式化输出
        if results:
            return format_recommendation_output(results, include_details=True)
        else:
            return "没有找到匹配的产品，请尝试调整您的需求描述。"
```

### 示例3：Web API接口（Flask）
```python
from flask import Flask, request, jsonify
from chair_recommender import get_recommendation, get_product_detail

app = Flask(__name__)

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """推荐API接口"""
    data = request.json
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': '缺少查询参数'}), 400
    
    results = get_recommendation(query, limit=5)
    return jsonify({'results': results})

@app.route('/api/product/<product_name>', methods=['GET'])
def product_detail(product_name):
    """产品详情API接口"""
    product = get_product_detail(product_name)
    if product:
        return jsonify(product)
    else:
        return jsonify({'error': '产品未找到'}), 404

if __name__ == '__main__':
    app.run(debug=True)
```

## 📊 知识库内容

### 覆盖的产品范围
- **300-500元价位**：7款入门级产品
- **500-1000元价位**：6款性价比产品  
- **1000元以上价位**：框架性描述+代表品牌
- **总计**：13款具体产品 + 多个品牌系列

### 产品信息维度
- 基本信息：名称、品牌、价格区间
- 适用参数：身高范围、体重范围
- 核心特点：材质、调节功能、设计亮点
- 优点缺点：详细优缺点分析
- 适用场景：游戏/办公/学习/午休等
- 推荐理由：根据用户需求的匹配原因

## 🧪 测试与验证

### 运行测试
```bash
python test_chair_search.py
```

### 测试用例示例
```python
# 测试各种查询
test_queries = [
    "180cm 80kg 1000元 游戏",
    "165cm 50kg 500元 办公", 
    "大身材 2000元 强支撑",
    "午休用 要能躺平",
    "腰疼 需要好支撑"
]

for query in test_queries:
    results = get_recommendation(query, limit=2)
    print(f"查询: {query} -> 找到{len(results)}个结果")
```

### 验证知识库加载
```python
from chair_recommender import get_knowledge_stats

stats = get_knowledge_stats()
print(f"产品总数: {stats['total_products']}")
print(f"品牌数量: {stats['brands_count']}")
print(f"价格分类: {stats['price_categories']}")
```

## 🔍 高级功能

### 自定义搜索权重
如果需要调整匹配算法，可以修改`search_chair_knowledge.py`中的`match_score`方法：

```python
# 默认权重分配：
# - 身高匹配：20分
# - 体重匹配：20分  
# - 预算匹配：20分
# - 关键词匹配：20分
# - 场景匹配：20分
```

### 扩展知识库
要添加新产品，可以直接编辑`ergonomic_chair_knowledge_base.md`文件，遵循现有格式。或使用`extract_products.py`工具从新数据源提取。

### 性能优化
- 首次加载会解析知识库，需要几秒钟时间
- 后续搜索在内存中进行，响应迅速
- 支持预加载和缓存机制

## ❓ 常见问题

### Q1: 知识库加载失败
**A**: 检查`ergonomic_chair_knowledge_base.md`文件路径是否正确。确保文件存在且可读。

### Q2: 搜索返回结果太少
**A**: 尝试使用更宽泛的查询词，或检查查询中的参数是否过于严格（如预算过低）。

### Q3: 如何添加新产品
**A**: 在知识库文件中按照现有格式添加新产品描述，或联系维护者更新。

### Q4: 能否支持英文查询
**A**: 当前版本主要支持中文查询，但可以扩展支持英文关键词。

### Q5: 如何提高匹配准确度
**A**: 在查询中包含更多关键信息：身高、体重、预算、使用场景、特殊需求等。

## 📞 技术支持

如果遇到问题或需要定制开发，请提供：
1. 具体的错误信息
2. 使用的查询示例
3. 期望的结果
4. 当前的实际结果

## 📄 许可证与声明

- 知识库基于B站公开视频内容整理，仅供参考
- 产品信息可能随时间变化，购买前请核实最新信息
- 推荐结果仅供参考，实际选择请结合个人试坐体验

---

**最后更新**: 2026年4月19日  
**版本**: v2.0  
**维护者**: 人体工学椅专家Skill开发团队

#!/usr/bin/env python3
"""
人体工学椅知识库模糊搜索工具

本工具提供对ergonomic_chair_knowledge_base.md的智能搜索功能，
支持根据身高、体重、预算、场景、关键词等进行模糊匹配。

主要功能：
1. 模糊搜索：自由文本查询，智能提取关键词
2. 精确匹配：根据具体参数组合推荐
3. 分类筛选：按价位、场景、身材类型等筛选
4. 产品对比：多款产品对比分析

调用示例：
```python
from search_chair_knowledge import ChairKnowledgeSearch

# 初始化搜索器
searcher = ChairKnowledgeSearch()

# 1. 模糊搜索（智能提取关键词）
results = searcher.fuzzy_search("180cm 80kg 1000元预算 打游戏用")

# 2. 精确匹配
results = searcher.exact_match(height=175, weight=70, budget=800, scene="游戏")

# 3. 分类筛选
results = searcher.filter_by_category(category="500-800元", scene="游戏")

# 4. 获取产品详情
product = searcher.get_product_detail("永艺 乐学派 Plus版")
```

依赖：Python 3.7+，无外部依赖
"""

import re
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
import copy

@dataclass
class ChairProduct:
    """人体工学椅产品数据结构"""
    # 基础信息
    name: str  # 产品名称
    brand: str  # 品牌
    price_range: str  # 价格区间
    
    # 适用参数
    height_min: Optional[int] = None  # 最小适用身高(cm)
    height_max: Optional[int] = None  # 最大适用身高(cm)
    weight_min: Optional[int] = None  # 最小适用体重(kg)
    weight_max: Optional[int] = None  # 最大适用体重(kg)
    
    # 特性
    scene: List[str] = None  # 适用场景
    features: List[str] = None  # 核心特点
    advantages: List[str] = None  # 优点
    disadvantages: List[str] = None  # 缺点
    
    # 材质配置
    material_type: str = ""  # 材质类型（网布/海绵/皮质）
    cushion_type: str = ""  # 坐垫类型
    
    # 可调节功能
    lumbar_adjust: List[str] = None  # 腰部调节功能
    headrest_adjust: List[str] = None  # 头枕调节功能
    armrest_adjust: List[str] = None  # 扶手调节功能
    seat_adjust: List[str] = None  # 坐垫调节功能
    
    # 来源信息
    description: str = ""  # 详细描述
    source_section: str = ""  # 来源章节
    
    def __post_init__(self):
        if self.scene is None:
            self.scene = []
        if self.features is None:
            self.features = []
        if self.advantages is None:
            self.advantages = []
        if self.disadvantages is None:
            self.disadvantages = []
        if self.lumbar_adjust is None:
            self.lumbar_adjust = []
        if self.headrest_adjust is None:
            self.headrest_adjust = []
        if self.armrest_adjust is None:
            self.armrest_adjust = []
        if self.seat_adjust is None:
            self.seat_adjust = []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return asdict(self)
    
    def __hash__(self):
        """使ChairProduct可哈希，用于集合操作"""
        # 使用名称和品牌的哈希值组合
        return hash((self.name, self.brand, self.price_range))
    
    def __eq__(self, other):
        """判断两个ChairProduct是否相等"""
        if not isinstance(other, ChairProduct):
            return False
        return (self.name == other.name and 
                self.brand == other.brand and 
                self.price_range == other.price_range)
    
    def match_score(self, height: Optional[int] = None, weight: Optional[int] = None,
                   budget: Optional[int] = None, keywords: List[str] = None) -> float:
        """
        计算匹配分数（0-100分）
        
        评分规则：
        1. 身高匹配：20分
        2. 体重匹配：20分
        3. 预算匹配：20分
        4. 关键词匹配：20分
        5. 场景匹配：20分
        """
        score = 0.0
        
        # 1. 身高匹配
        if height is not None:
            if self.height_min is not None and self.height_max is not None:
                if self.height_min <= height <= self.height_max:
                    score += 20  # 完全匹配
                elif self.height_min <= height <= self.height_max + 5:
                    score += 15  # 接近匹配
                elif self.height_min - 5 <= height <= self.height_max + 10:
                    score += 10  # 部分匹配
            elif self.height_min is not None and height >= self.height_min:
                score += 15
            elif self.height_max is not None and height <= self.height_max:
                score += 15
        
        # 2. 体重匹配
        if weight is not None:
            if self.weight_min is not None and self.weight_max is not None:
                if self.weight_min <= weight <= self.weight_max:
                    score += 20
                elif self.weight_min <= weight <= self.weight_max + 10:
                    score += 15
                elif self.weight_min - 10 <= weight <= self.weight_max + 20:
                    score += 10
            elif self.weight_min is not None and weight >= self.weight_min:
                score += 15
            elif self.weight_max is not None and weight <= self.weight_max:
                score += 15
        
        # 3. 预算匹配（需要从price_range中解析价格）
        if budget is not None:
            price_match = self._match_budget(budget)
            if price_match == "perfect":
                score += 20
            elif price_match == "good":
                score += 15
            elif price_match == "ok":
                score += 10
        
        # 4. 关键词匹配
        if keywords:
            text_to_check = f"{self.name} {self.brand} {self.description} {' '.join(self.features)}"
            text_to_check = text_to_check.lower()
            matched_keywords = sum(1 for kw in keywords if kw.lower() in text_to_check)
            if matched_keywords > 0:
                score += (matched_keywords / len(keywords)) * 20
        
        # 5. 场景匹配（通过keywords中的场景词匹配）
        if keywords:
            scene_keywords = ["游戏", "电竞", "办公", "学习", "久坐", "家用", "午休", "休息"]
            scene_matched = any(scene in ' '.join(keywords) for scene in scene_keywords)
            if scene_matched:
                # 检查产品是否适合该场景
                product_scenes = ' '.join(self.scene).lower()
                query_scenes = ' '.join([kw for kw in keywords if any(s in kw for s in scene_keywords)]).lower()
                if any(qs in product_scenes for qs in query_scenes.split()):
                    score += 20
        
        return min(score, 100)
    
    def _match_budget(self, budget: int) -> str:
        """预算匹配程度"""
        # 从price_range中提取价格范围
        # 格式可能为："约350元"、"449元"、"500-800元"等
        price_text = self.price_range
        
        # 提取数字
        numbers = re.findall(r'\d+', price_text)
        if not numbers:
            return "unknown"
        
        if len(numbers) == 1:
            # 单个价格
            price = int(numbers[0])
            if price <= budget <= price * 1.2:
                return "perfect"
            elif price * 0.8 <= budget <= price * 1.5:
                return "good"
            else:
                return "ok"
        elif len(numbers) >= 2:
            # 价格范围
            price_min = int(numbers[0])
            price_max = int(numbers[1]) if len(numbers) > 1 else price_min * 1.5
            
            if price_min <= budget <= price_max:
                return "perfect"
            elif price_min * 0.8 <= budget <= price_max * 1.2:
                return "good"
            else:
                return "ok"
        
        return "unknown"


class ChairKnowledgeSearch:
    """人体工学椅知识库搜索器"""
    
    def __init__(self, knowledge_file: str = None):
        """
        初始化搜索器
        
        Args:
            knowledge_file: 知识库文件路径，默认为 ergonomic_chair_knowledge_base.md
        """
        if knowledge_file is None:
            knowledge_file = "/Users/xiaodu/CodeBuddy/20260418205200/ergonomic_chair_knowledge_base.md"
        
        self.knowledge_file = knowledge_file
        self.products = []  # 所有产品列表
        self.brands = {}  # 品牌索引
        self.price_categories = {}  # 价格分类索引
        self.scene_index = {}  # 场景索引
        
        # 加载知识库
        self._load_knowledge()
    
    def _load_knowledge(self):
        """加载并解析知识库文件"""
        print(f"正在加载知识库: {self.knowledge_file}")
        
        try:
            with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            print(f"错误：知识库文件不存在: {self.knowledge_file}")
            print("请确保 ergonomic_chair_knowledge_base.md 文件存在")
            return
        
        # 解析产品信息
        self._parse_products(content)
        print(f"知识库加载完成，共加载 {len(self.products)} 个产品")
        
        # 构建索引
        self._build_indexes()
    
    def _parse_products(self, content: str):
        """从知识库内容中解析产品信息"""
        # 按章节分割
        sections = content.split('## ')
        
        # 查找产品推荐部分（第三部分）
        for i, section in enumerate(sections):
            if section.startswith('三、完整产品推荐库'):
                product_section = sections[i]
                break
        else:
            # 如果没有找到，使用整个内容
            product_section = content
        
        # 解析每个产品
        self._parse_product_list(product_section)
    
    def _parse_product_list(self, content: str):
        """解析产品列表"""
        # 按产品标题分割
        lines = content.split('\n')
        
        current_product = None
        current_field = None
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # 跳过空行
            if not line:
                continue
            
            # 检查是否是产品标题（包含产品序号）
            if re.match(r'^####? 产品\d+：', line) or re.match(r'^### \d+\.\d+\.\d+ ', line):
                # 保存上一个产品
                if current_product:
                    self.products.append(current_product)
                
                # 解析新产品
                product_name = re.sub(r'^####? 产品\d+：', '', line)
                product_name = re.sub(r'^### \d+\.\d+\.\d+ ', '', product_name)
                
                # 提取品牌和名称
                brand = self._extract_brand(product_name)
                
                current_product = ChairProduct(
                    name=product_name.strip(),
                    brand=brand,
                    price_range="",
                    source_section=line[:100]
                )
                current_field = None
            
            # 检查是否是字段标题
            elif line.startswith('- **价格**：'):
                current_field = 'price'
                price_match = re.search(r'- \*\*价格\*\*：(.*)', line)
                if price_match and current_product:
                    current_product.price_range = price_match.group(1).strip()
            
            elif line.startswith('- **适合身高**：'):
                current_field = 'height'
                height_match = re.search(r'- \*\*适合身高\*\*：(.*)', line)
                if height_match and current_product:
                    height_text = height_match.group(1).strip()
                    # 提取身高范围
                    height_nums = re.findall(r'\d+', height_text)
                    if len(height_nums) >= 2:
                        current_product.height_min = int(height_nums[0])
                        current_product.height_max = int(height_nums[1])
            
            elif line.startswith('- **定位**：'):
                current_field = 'position'
            
            elif line.startswith('- **核心特点**：'):
                current_field = 'features'
            
            elif line.startswith('- ✅'):
                # 优点
                if current_product and current_field == 'features':
                    feature = line.replace('- ✅', '').strip()
                    current_product.features.append(feature)
            
            elif line.startswith('- ❌'):
                # 缺点
                if current_product:
                    disadvantage = line.replace('- ❌', '').strip()
                    current_product.disadvantages.append(disadvantage)
            
            elif line.startswith('- **适用人群**：'):
                current_field = 'applicable'
            
            elif current_product and current_field:
                # 继续解析当前字段
                if current_field == 'features':
                    current_product.features.append(line.strip())
                elif current_field == 'description':
                    current_product.description += line + " "
        
        # 添加最后一个产品
        if current_product:
            self.products.append(current_product)
        
        # 如果解析到的产品太少，使用简化的手动解析
        if len(self.products) < 5:
            print("自动解析产品较少，使用预设产品数据")
            self._load_preset_products()
    
    def _load_preset_products(self):
        """加载预设产品数据（当自动解析失败时使用）"""
        preset_products = [
            ChairProduct(
                name="黑白调 P2带（P2 Plus）",
                brand="黑白调",
                price_range="约350元",
                height_min=165,
                height_max=180,
                scene=["办公", "入门"],
                features=["二维翻折扶手", "后仰角度五级锁定", "头枕三维调节"],
                advantages=["价格便宜", "收纳功能好"],
                disadvantages=["固定式腰靠位置偏低", "底盘弹力弱"]
            ),
            ChairProduct(
                name="永艺 乐学派 Plus版（海绵）",
                brand="永艺",
                price_range="449元",
                height_min=165,
                height_max=180,
                weight_max=90,
                scene=["办公", "学习", "家用"],
                features=["四档重力感应底盘", "连动扶手", "三维头枕", "单背腰底双指撑"],
                advantages=["性价比之王", "后仰体验好", "腰底双撑技术"],
                disadvantages=["体型偏大", "大体型用户可能觉得偏软"]
            ),
            ChairProduct(
                name="京东京造 ZL Pro",
                brand="京东京造",
                price_range="300多元",
                height_max=190,
                scene=["办公"],
                features=["三档力度可调腰靠", "前进设计全面贴合", "出使坐高大使大"],
                advantages=["腰靠调节丰富", "背部贴合好"],
                disadvantages=["扶手固定设计", "后扬力度偏软"]
            ),
            ChairProduct(
                name="横明 逆袭者 第2代",
                brand="横明",
                price_range="约400-500元",
                height_min=160,
                height_max=175,
                scene=["小身材专用", "办公学习"],
                features=["纯柔性腰背设计", "内收型无压迫感", "三定双手头枕", "坐深可调"],
                advantages=["小身材完美适配", "无大腿压迫", "性价比高"],
                disadvantages=["头枕升降幅度有限", "后进步体验偏热"]
            ),
            ChairProduct(
                name="行临 C700",
                brand="行临",
                price_range="约800元",
                height_min=165,
                height_max=180,
                weight_min=50,
                weight_max=90,
                scene=["办公", "品质追求"],
                features=["无极调节腰脱", "双关节投展调节", "全功能扶手", "做工质感优秀"],
                advantages=["模具精度高", "腰股低股支撑", "调节功能丰富"],
                disadvantages=["轮子噪音", "后仰体验一般"]
            ),
        ]
        
        self.products.extend(preset_products)
    
    def _extract_brand(self, product_name: str) -> str:
        """从产品名称中提取品牌"""
        brands = [
            "黑白调", "永艺", "京东京造", "京造", "横明", "行临", 
            "AVERSIT", "网易严选", "网易", "西昊", "保友", "迩高迈思",
            "冈村", "赫曼米勒", "赫曼米勒"
        ]
        
        for brand in brands:
            if brand in product_name:
                return brand
        
        # 如果没有匹配到已知品牌，返回第一个词作为品牌
        parts = product_name.split()
        return parts[0] if parts else "未知品牌"
    
    def _build_indexes(self):
        """构建索引以加速搜索"""
        # 品牌索引
        for product in self.products:
            brand = product.brand
            if brand not in self.brands:
                self.brands[brand] = []
            self.brands[brand].append(product)
        
        # 价格分类索引
        for product in self.products:
            price_text = product.price_range
            if "300" in price_text or "350" in price_text or "400" in price_text:
                category = "300-500元"
            elif "500" in price_text or "600" in price_text or "700" in price_text or "800" in price_text:
                category = "500-800元"
            elif "900" in price_text or "1000" in price_text:
                category = "800-1000元"
            elif "1500" in price_text or "2000" in price_text:
                category = "1000元以上"
            else:
                category = "其他"
            
            if category not in self.price_categories:
                self.price_categories[category] = []
            self.price_categories[category].append(product)
        
        # 场景索引（简化版）
        scene_keywords = {
            "游戏": ["游戏", "电竞"],
            "办公": ["办公", "工作"],
            "学习": ["学习", "学生"],
            "午休": ["午休", "休息", "躺平"],
            "小身材": ["小身材", "小体型"],
            "大身材": ["大身材", "大体型", "大体型"]
        }
        
        for scene, keywords in scene_keywords.items():
            self.scene_index[scene] = []
            for product in self.products:
                product_text = f"{product.name} {product.description} {' '.join(product.features)}"
                if any(keyword in product_text for keyword in keywords):
                    self.scene_index[scene].append(product)
    
    def fuzzy_search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        模糊搜索 - 根据自由文本查询返回匹配产品
        
        Args:
            query: 自由文本查询，如 "180cm 80kg 1000元预算 打游戏用"
            limit: 返回结果数量限制
            
        Returns:
            按匹配度排序的产品列表
        """
        print(f"执行模糊搜索: {query}")
        
        # 从查询中提取关键信息
        height, weight, budget, keywords = self._parse_query(query)
        
        print(f"解析结果: 身高={height}cm, 体重={weight}kg, 预算={budget}元, 关键词={keywords}")
        
        # 计算每个产品的匹配分数
        scored_products = []
        for product in self.products:
            score = product.match_score(height, weight, budget, keywords)
            if score > 0:  # 只返回有匹配的产品
                scored_products.append((score, product))
        
        # 按分数排序
        scored_products.sort(key=lambda x: x[0], reverse=True)
        
        # 转换为字典格式
        results = []
        for score, product in scored_products[:limit]:
            product_dict = product.to_dict()
            product_dict['match_score'] = round(score, 2)
            results.append(product_dict)
        
        return results
    
    def exact_match(self, height: Optional[int] = None, weight: Optional[int] = None,
                   budget: Optional[int] = None, scene: Optional[str] = None,
                   limit: int = 5) -> List[Dict[str, Any]]:
        """
        精确匹配 - 根据具体参数推荐
        
        Args:
            height: 身高(cm)
            weight: 体重(kg)
            budget: 预算(元)
            scene: 使用场景（游戏/办公/学习/午休等）
            limit: 返回结果数量限制
            
        Returns:
            按匹配度排序的产品列表
        """
        print(f"执行精确匹配: 身高={height}cm, 体重={weight}kg, 预算={budget}元, 场景={scene}")
        
        # 构建关键词列表
        keywords = []
        if scene:
            keywords.append(scene)
        
        # 计算匹配分数
        scored_products = []
        for product in self.products:
            score = product.match_score(height, weight, budget, keywords)
            if score > 0:
                scored_products.append((score, product))
        
        # 如果有场景参数，额外加权
        if scene:
            for i, (score, product) in enumerate(scored_products):
                if scene in ' '.join(product.scene).lower() or any(scene in feat.lower() for feat in product.features):
                    score += 10
                scored_products[i] = (score, product)
        
        # 排序
        scored_products.sort(key=lambda x: x[0], reverse=True)
        
        # 转换为字典格式
        results = []
        for score, product in scored_products[:limit]:
            product_dict = product.to_dict()
            product_dict['match_score'] = round(score, 2)
            results.append(product_dict)
        
        return results
    
    def filter_by_category(self, category: str = None, scene: str = None,
                          brand: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        分类筛选 - 按类别筛选产品
        
        Args:
            category: 价格分类（300-500元/500-800元/800-1000元/1000元以上）
            scene: 使用场景
            brand: 品牌
            limit: 返回结果数量限制
            
        Returns:
            筛选后的产品列表
        """
        filtered_products = self.products
        
        # 按价格分类筛选
        if category and category in self.price_categories:
            filtered_products = [p for p in filtered_products if p in self.price_categories[category]]
        
        # 按场景筛选
        if scene and scene in self.scene_index:
            scene_products = set(self.scene_index[scene])
            filtered_products = [p for p in filtered_products if p in scene_products]
        
        # 按品牌筛选
        if brand and brand in self.brands:
            brand_products = set(self.brands[brand])
            filtered_products = [p for p in filtered_products if p in brand_products]
        
        # 转换为字典格式
        results = []
        for product in filtered_products[:limit]:
            product_dict = product.to_dict()
            product_dict['match_score'] = 50.0  # 默认分数
            results.append(product_dict)
        
        return results
    
    def get_product_detail(self, product_name: str) -> Optional[Dict[str, Any]]:
        """
        获取特定产品的详细信息
        
        Args:
            product_name: 产品名称或部分名称
            
        Returns:
            产品详细信息，如果未找到返回None
        """
        # 模糊匹配产品名称
        for product in self.products:
            if product_name in product.name or product.name in product_name:
                product_dict = product.to_dict()
                product_dict['match_score'] = 100.0
                return product_dict
        
        # 如果没有完全匹配，尝试部分匹配
        product_name_lower = product_name.lower()
        for product in self.products:
            if product_name_lower in product.name.lower():
                product_dict = product.to_dict()
                product_dict['match_score'] = 95.0
                return product_dict
        
        return None
    
    def compare_products(self, product_names: List[str]) -> List[Dict[str, Any]]:
        """
        比较多个产品
        
        Args:
            product_names: 产品名称列表
            
        Returns:
            产品对比列表
        """
        products = []
        for name in product_names:
            product = self.get_product_detail(name)
            if product:
                products.append(product)
        
        return products
    
    def get_recommendation_by_budget(self, budget: int, scene: str = None) -> List[Dict[str, Any]]:
        """
        根据预算推荐产品
        
        Args:
            budget: 预算金额(元)
            scene: 使用场景（可选）
            
        Returns:
            推荐产品列表
        """
        # 确定预算分类
        if budget < 500:
            category = "300-500元"
        elif budget < 800:
            category = "500-800元"
        elif budget < 1000:
            category = "800-1000元"
        else:
            category = "1000元以上"
        
        # 获取该分类下的产品
        if category in self.price_categories:
            candidates = self.price_categories[category]
        else:
            candidates = self.products
        
        # 如果有场景要求，进一步筛选
        if scene and scene in self.scene_index:
            scene_products = set(self.scene_index[scene])
            candidates = [p for p in candidates if p in scene_products]
        
        # 按预算匹配度排序
        scored_products = []
        for product in candidates:
            budget_match = product._match_budget(budget)
            if budget_match == "perfect":
                score = 100
            elif budget_match == "good":
                score = 80
            elif budget_match == "ok":
                score = 60
            else:
                score = 40
            
            scored_products.append((score, product))
        
        # 排序
        scored_products.sort(key=lambda x: x[0], reverse=True)
        
        # 转换为字典格式
        results = []
        for score, product in scored_products[:5]:
            product_dict = product.to_dict()
            product_dict['match_score'] = score
            results.append(product_dict)
        
        return results
    
    def _parse_query(self, query: str) -> Tuple[Optional[int], Optional[int], Optional[int], List[str]]:
        """
        解析自由文本查询，提取关键信息
        
        Returns:
            (身高, 体重, 预算, 关键词列表)
        """
        # 初始化
        height = None
        weight = None
        budget = None
        keywords = []
        
        # 转换为小写便于处理
        query_lower = query.lower()
        
        # 提取身高（支持多种格式）
        height_patterns = [
            r'(\d+)cm', r'(\d+)\s*厘米', r'身高\s*(\d+)', r'(\d+)\s*身高'
        ]
        for pattern in height_patterns:
            match = re.search(pattern, query_lower)
            if match:
                height = int(match.group(1))
                break
        
        # 提取体重（支持斤和公斤）
        weight_patterns = [
            r'(\d+)\s*kg', r'(\d+)\s*公斤', r'体重\s*(\d+)', 
            r'(\d+)\s*体重', r'(\d+)\s*斤'
        ]
        for pattern in weight_patterns:
            match = re.search(pattern, query_lower)
            if match:
                weight_val = int(match.group(1))
                # 如果是"斤"，转换为公斤
                if "斤" in pattern:
                    weight = weight_val / 2
                else:
                    weight = weight_val
                break
        
        # 提取预算
        budget_patterns = [
            r'(\d+)\s*元', r'预算\s*(\d+)', r'(\d+)\s*预算', 
            r'(\d+)\s*块钱', r'价位\s*(\d+)'
        ]
        for pattern in budget_patterns:
            match = re.search(pattern, query_lower)
            if match:
                budget = int(match.group(1))
                break
        
        # 提取场景关键词
        scene_keywords = ["游戏", "电竞", "办公", "工作", "学习", "学生", 
                         "家用", "久坐", "午休", "休息", "躺平", "睡觉"]
        
        for keyword in scene_keywords:
            if keyword in query:
                keywords.append(keyword)
        
        # 提取其他关键词
        other_keywords = ["小身材", "大身材", "大体型", "偏瘦", "偏胖",
                         "腰疼", "腰痛", "颈椎", "透气", "网布", "海绵"]
        
        for keyword in other_keywords:
            if keyword in query:
                keywords.append(keyword)
        
        # 如果没有明确的关键词，使用查询中的名词作为关键词
        if not keywords:
            # 简单的名词提取（中文）
            words = re.findall(r'[\u4e00-\u9fff]{2,}', query)
            keywords.extend(words[:5])  # 取前5个中文字词
        
        return height, weight, budget, keywords
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取知识库统计信息"""
        return {
            "total_products": len(self.products),
            "brands_count": len(self.brands),
            "price_categories": list(self.price_categories.keys()),
            "scenes_available": list(self.scene_index.keys())
        }


def main():
    """命令行测试函数"""
    print("人体工学椅知识库搜索工具")
    print("=" * 50)
    
    # 初始化搜索器
    searcher = ChairKnowledgeSearch()
    
    stats = searcher.get_statistics()
    print(f"知识库统计: {stats['total_products']}个产品, {stats['brands_count']}个品牌")
    print(f"价格分类: {', '.join(stats['price_categories'])}")
    print(f"可用场景: {', '.join(stats['scenes_available'])}")
    print()
    
    # 示例搜索
    print("示例搜索1: 模糊搜索 '180cm 80kg 1000元 打游戏'")
    results = searcher.fuzzy_search("180cm 80kg 1000元 打游戏", limit=3)
    print(f"找到 {len(results)} 个结果")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result['name']} (匹配度: {result['match_score']}分)")
        print(f"     价格: {result['price_range']}, 适合身高: {result['height_min']}-{result['height_max']}cm")
    print()
    
    print("示例搜索2: 精确匹配 height=175, weight=70, budget=800, scene='游戏'")
    results = searcher.exact_match(height=175, weight=70, budget=800, scene="游戏", limit=3)
    print(f"找到 {len(results)} 个结果")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result['name']} (匹配度: {result['match_score']}分)")
    print()
    
    print("示例搜索3: 按分类筛选 category='500-800元', scene='游戏'")
    results = searcher.filter_by_category(category="500-800元", scene="游戏", limit=3)
    print(f"找到 {len(results)} 个结果")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result['name']}")
    print()
    
    print("示例搜索4: 获取产品详情 '永艺 乐学派 Plus版'")
    product = searcher.get_product_detail("永艺 乐学派 Plus版")
    if product:
        print(f"产品: {product['name']}")
        print(f"品牌: {product['brand']}")
        print(f"价格: {product['price_range']}")
        print(f"特点: {', '.join(product['features'][:3])}")
    else:
        print("未找到该产品")
    print()
    
    print("示例搜索5: 按预算推荐 budget=700, scene='办公'")
    results = searcher.get_recommendation_by_budget(budget=700, scene="办公")
    print(f"找到 {len(results)} 个推荐")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result['name']} (预算匹配度: {result['match_score']}分)")


if __name__ == "__main__":
    main()

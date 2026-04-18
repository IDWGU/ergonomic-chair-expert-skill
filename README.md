# 人体工学椅专家Skill (Ergonomic Chair Expert Skill)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

> 基于B站视频深度分析的人体工学椅智能推荐系统，集成到女娲技能（Nuwa Skill）生态中，实现自然语言查询的个性化椅子推荐。

## 🎯 项目概述

本项目是一个人体工学椅专业知识库与智能推荐系统，基于B站两位UP主的深度评测视频（共计98分钟，15,128行字幕）和898条用户评论数据构建。通过自然语言处理技术，系统能够理解用户的身高、体重、预算、使用场景等需求，提供精准的椅子推荐。

**核心特性：**
- 📊 **数据驱动**：基于真实用户评论和UP主专业评测
- 🤖 **智能推荐**：自然语言查询，多维度匹配算法
- 🔧 **易集成**：提供简洁API，轻松集成到Skill中
- 📱 **多场景**：支持命令行、Web API、Skill集成等多种使用方式

## 🌿 与女娲技能（Nuwa Skill）的关系

本项目作为**女娲技能（Huashu Nuwa Skill）生态系统**的一个专业分支技能，专注于人体工学椅选购领域。女娲技能是一个通过深度调研生成人物思维框架的AI技能平台，本项目继承了其深度分析和思维框架提炼的核心能力，并应用于具体的产品推荐场景。

**集成方式：**
- 作为独立Skill直接调用
- 作为女娲技能的插件模块
- 提供标准API供其他Skill集成

## 🙏 数据来源与致谢

本项目的知识库基于以下两位B站UP主的深度评测视频构建，特此致谢：

### 1. 【逆狱】- 《2026年4月人体工学椅推荐》
- **视频链接**：https://www.bilibili.com/video/BV1W3QFBiEwq
- **内容特色**：50分钟深度评测，7,852行字幕，涵盖618前瞻+新品解析
- **UP主风格**：专业客观，绝不恰饭，数据详实

### 2. 【26年4月人体工学椅推荐】- 《万字文案零废话》
- **视频链接**：https://www.bilibili.com/video/BV1CEAJzXESc
- **内容特色**：48分钟全面解析，7,276行字幕，零废话干货
- **UP主风格**：简洁高效，绝无恰饭，直击要点

**特别感谢**两位UP主的无私分享和专业评测，为人体工学椅选购领域提供了宝贵的参考依据。

## 🚀 快速开始

### 环境要求
- Python 3.8+
- 无需额外依赖（仅标准库）

### 安装与使用

1. **克隆仓库**
```bash
git clone https://github.com/your-username/ergonomic-chair-expert-skill.git
cd ergonomic-chair-expert-skill
```

2. **基本使用示例**
```python
import sys
sys.path.append("./tools")

from chair_recommender import recommend_chair

# 简单查询
result = recommend_chair("180cm 80kg 1000元 打游戏用")
print(result)

# 详细推荐
results = recommend_chair("165cm 50kg 500元 办公学习", detail_level="detail")
```

3. **集成到Skill中**
```python
from chair_recommender import get_recommendation, format_recommendation_output

class ErgonomicChairSkill:
    def process(self, user_input):
        results = get_recommendation(user_input, limit=3)
        return format_recommendation_output(results)
```

## 📁 项目结构

```
.
├── ergonomic_chair_knowledge_base.md   # 核心知识库（产品数据）
├── tools/
│   ├── search_chair_knowledge.py       # 搜索引擎核心模块
│   ├── chair_recommender.py            # Skill调用接口（推荐使用）
│   ├── example_skill_usage.py          # Skill集成示例
│   └── extract_products.py             # 产品提取工具（开发用）
├── test_chair_search.py                # 功能测试脚本
├── recommend_two_users.py              # 双用户推荐案例
├── dual_user_recommendation_case.md    # 完整案例分析
└── README_SKILL_INTEGRATION.md         # 详细集成文档
```

## 🔧 核心API

### 智能推荐
```python
from chair_recommender import get_recommendation

results = get_recommendation(
    query="身高180cm体重80kg预算1000元主要打游戏用",
    limit=3  # 返回结果数量
)
```

### 产品详情
```python
from chair_recommender import get_product_detail

product = get_product_detail("永艺 乐学派 Plus版")
```

### 预算推荐
```python
from chair_recommender import get_recommendation_by_budget

results = get_recommendation_by_budget(
    budget=800,       # 预算金额（元）
    scene="办公",     # 使用场景
    limit=3
)
```

### 产品对比
```python
from chair_recommender import compare_products

comparison = compare_products([
    "永艺 乐学派 Plus版",
    "黑白调 P2带",
    "行临 C700"
])
```

## 📊 知识库内容

### 覆盖产品范围
- **300-500元价位**：7款入门级产品
- **500-1000元价位**：6款性价比产品  
- **1000元以上价位**：框架性描述+代表品牌
- **总计**：13款具体产品 + 多个品牌系列

### 信息维度
- 基本信息：名称、品牌、价格区间
- 适用参数：身高范围、体重范围
- 核心特点：材质、调节功能、设计亮点
- 优点缺点：详细优缺点分析
- 适用场景：游戏/办公/学习/午休等
- 推荐理由：根据用户需求的匹配原因

## 🧪 测试验证

运行测试脚本：
```bash
python test_chair_search.py
```

测试用例包括：
- 不同身高体重预算组合
- 各种使用场景
- 特殊需求查询

## 📈 应用案例

### 双用户同步推荐案例
项目包含完整的双用户推荐案例分析，展示如何同时处理多个用户需求：
- 用户1：178cm/80kg/2000元/游戏办公
- 用户2：165cm/70kg/2000元/办公

详细分析见：[dual_user_recommendation_case.md](dual_user_recommendation_case.md)

## 🔄 持续集成

本项目配置了GitHub Actions工作流，确保代码质量：
- 自动运行单元测试
- 代码风格检查
- 知识库完整性验证

## 🤝 贡献指南

欢迎贡献！请参考以下步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 贡献方向
- 扩展知识库（新产品、新品牌）
- 改进匹配算法
- 添加新功能（如对比工具、预算分析）
- 文档改进
- Bug修复

## 📄 许可证

本项目基于 MIT 许可证开源 - 查看 [LICENSE](LICENSE) 文件了解详情。

## ⚠️ 免责声明

1. **信息时效性**：推荐基于2026年4月数据，产品可能更新
2. **个体差异性**：推荐基于平均身材和常见需求，特殊体型需试坐
3. **试坐不可替代**：网上评测再详细，不如亲自坐15分钟
4. **价格变动**：促销活动可能显著影响实际价格
5. **健康建议**：如有关节或脊椎疾病，请咨询医生意见

---

**项目维护者**：人体工学椅专家Skill开发团队  
**最后更新**：2026年4月19日  
**版本**：v2.0  
**关联技能**：女娲技能（Huashu Nuwa Skill）生态系统
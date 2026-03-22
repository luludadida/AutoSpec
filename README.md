# 🚗 AutoOracle — 汽车产品智能定义引擎

> **以MiroFish群体智能为底座，专为汽车行业产品规划而生**  
> *Product Definition × Configuration Intelligence × Pricing Prediction*

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL%203.0-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-green.svg)](https://www.python.org/)
[![Node.js 20+](https://img.shields.io/badge/node-20+-brightgreen.svg)](https://nodejs.org/)

---

## 💡 是什么？

AutoOracle 是一个面向汽车行业的**产品定义预测引擎**。你可以用它回答：

```
"理想L9 一年后应该搭载哪些配置，才能在市场竞争中胜出？"
"我们公司正在规划一款30万级SUV，两年后上市，产品定义、配置、定价应如何设计？"
"如果比亚迪在18个月内推出新款汉EV，我们的应对策略是什么？"
```

与传统产品规划工具不同，AutoOracle **不做静态分析**，而是：

1. 构建包含**消费者、竞品、供应链、政策**四类智能体的动态沙盘
2. 在沙盘中演化数千次交互，让市场博弈自发涌现
3. 输出**有理有据、可反驳的产品规划建议报告**

---

## 🧠 架构哲学

### 核心洞见：产品定义是多方博弈的均衡

汽车产品定义从来不是"工程师拍脑袋"的结果，而是四股力量博弈的均衡点：

```
消费者预期演化（需求侧）
    ↕ 博弈
竞品配置军备竞赛（供给侧竞争）
    ↕ 约束
供应链成本窗口（技术可行性）
    ↕ 框定
品牌定位护城河（差异化边界）
```

传统分析工具只做静态快照；AutoOracle 用 Agent 仿真捕捉这四力的**动态演化轨迹**。

### 与MiroFish的关系

```
MiroFish（通用群体智能引擎）
    ↓  继承
AutoOracle（汽车行业垂直落地）
    ↓  扩展
+ 汽车行业种子数据Schema
+ 消费者画像Agent库（细分市场×购买旅程）
+ 竞品Agent（竞品经理人格建模）
+ 供应链成本Agent（零部件价格曲线）
+ 政策Agent（双积分、NEV补贴等）
+ 产品规划专用ReportAgent
```

---

## 🏗️ 系统架构

```
AutoOracle/
├── agents/                    # 四类核心智能体
│   ├── consumer/              # 消费者智能体群
│   │   ├── persona_factory.py # 按细分市场生成消费者画像
│   │   ├── need_evolution.py  # 需求演化模型
│   │   └── purchase_journey.py
│   ├── competitor/            # 竞品智能体
│   │   ├── product_manager.py # 竞品产品经理人格
│   │   ├── strategy_inference.py
│   │   └── roadmap_predictor.py
│   ├── supplier/              # 供应链智能体
│   │   ├── cost_curve.py      # 零部件成本预测曲线
│   │   └── tech_readiness.py  # 技术成熟度评估
│   └── policy/                # 政策环境智能体
│       ├── regulation_tracker.py
│       └── subsidy_model.py
│
├── core/                      # 仿真引擎
│   ├── simulation/
│   │   ├── engine.py          # 主仿真循环
│   │   ├── world_builder.py   # 从种子数据构建世界
│   │   └── time_stepper.py    # 时序推演（月/季度粒度）
│   ├── rag/
│   │   ├── graph_builder.py   # 汽车行业GraphRAG
│   │   ├── spec_encoder.py    # 配置参数向量化
│   │   └── market_index.py    # 市场数据检索
│   └── report/
│       ├── report_agent.py    # 产品规划ReportAgent
│       ├── config_synthesizer.py  # 配置建议综合器
│       └── price_optimizer.py     # 定价策略优化
│
├── data/                      # 数据层
│   ├── seeds/                 # 种子数据模板
│   │   └── seed_schema.py
│   ├── market/                # 市场数据爬取/导入
│   │   ├── sales_data.py
│   │   └── spec_crawler.py
│   └── specs/                 # 竞品配置数据库
│       └── spec_database.py
│
├── frontend/                  # Web界面
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── QueryInput.jsx     # 产品规划问题输入
│   │   │   ├── SimulationView.jsx # 沙盘演化可视化
│   │   │   └── ReportView.jsx     # 产品规划报告
│   │   └── components/
│   └── package.json
│
├── config/
│   ├── .env.example
│   └── agent_profiles.yaml    # 智能体人格配置
│
├── main.py                    # 入口
└── README.md
```

---

## 🚀 快速开始

### 1. 安装

```bash
git clone https://github.com/yourname/AutoOracle.git
cd AutoOracle

# 一键安装
npm run setup:all

# 配置环境变量
cp config/.env.example .env
```

### 2. 配置 `.env`

```env
# LLM（推荐 Qwen-Plus 或 GPT-4o）
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL_NAME=qwen-plus

# 记忆持久化（Zep Cloud 免费版足够）
ZEP_API_KEY=your_zep_api_key

# 数据源（可选：接入懂车帝/汽车之家API提升数据质量）
AUTO_DATA_API_KEY=optional
```

### 3. 运行

```bash
python main.py
# 访问 http://localhost:3000
```

---

## 💬 使用示例

### 示例1：现有产品迭代规划

```
输入：
  产品：理想L9
  规划周期：12个月后上市
  核心问题：配置、定价如何调整才能守住30万+市场份额

AutoOracle将：
  1. 爬取/导入理想L9当前配置、销量、用户评价作为种子
  2. 生成：目标用户群智能体×500、竞品产品经理智能体×8
     （问界M9、蔚来ES6、宝马X5等）
  3. 时序推演12个月市场博弈
  4. 输出：推荐配置清单（含优先级）+ 建议零售价区间 + 差异化卖点
```

### 示例2：新车型从零定义

```
输入：
  项目代号：Project Phoenix
  上市时间：24个月后
  目标市场：20-25万 纯电轿车
  品牌：某自主品牌（可匿名）

AutoOracle将：
  1. 构建2026年底的竞争环境预测模型
  2. 演化消费者需求迁移路径
  3. 推演供应链成本下降曲线（智驾芯片、激光雷达等）
  4. 输出：产品定义文档（PD）草稿
     - 推荐定位与差异化主轴
     - 标配/选配配置矩阵（含成本测算）
     - 建议指导价与价格结构
     - 关键风险与对冲策略
```

---

## 🤖 智能体设计

### 消费者智能体（Consumer Agents）

每个消费者Agent具备：
- **静态属性**：收入段、家庭结构、城市线级、当前用车情况
- **动态记忆**：接触到的竞品信息、口碑、媒体评测
- **决策逻辑**：效用函数（基于价格敏感度×配置权重×品牌偏好）

```python
# 消费者Agent示例
ConsumerAgent(
    persona="35岁，二孩家庭，年收入50万，换购需求",
    city_tier=1,
    current_vehicle="宝马X3 2020款",
    consideration_set=["理想L9", "问界M9", "宝马X5"],
    priority_features=["智驾", "空间", "品牌面子"],
    price_ceiling=450000,
    memory_window=90  # 天
)
```

### 竞品智能体（Competitor Agents）

每个竞品Agent模拟竞品产品经理的决策逻辑：
- 基于公开信息推断竞品产品路线图
- 对价格战信号的反应模型
- 配置升级的周期性规律

### 供应链成本智能体（Cost Agents）

追踪核心零部件成本曲线：
- 激光雷达：价格下降预测曲线
- 座舱芯片（高通8155/8295等）
- 电池Pack成本（$/kWh）
- 智驾算力平台

---

## 📊 输出格式

### 产品规划报告（Product Definition Report）

```json
{
  "product_name": "理想L9 2026款",
  "simulation_cycles": 1200,
  "planning_horizon_months": 12,
  
  "recommended_configs": {
    "must_have": [
      {"feature": "城市NOA全国都能开", "priority": 1, "reason": "...", "cost_delta": "+3000"},
      {"feature": "双联屏升级为三联屏", "priority": 2, "reason": "...", "cost_delta": "+800"}
    ],
    "nice_to_have": [...],
    "drop_from_standard": [...]
  },
  
  "pricing_recommendation": {
    "suggested_range": [459000, 499000],
    "rationale": "...",
    "competitive_context": "..."
  },
  
  "differentiation_axis": "...",
  
  "risk_scenarios": [
    {"scenario": "问界M9降价3万", "probability": 0.35, "recommended_response": "..."}
  ],
  
  "confidence_score": 0.73
}
```

---

## 🗺️ Roadmap

| 阶段 | 目标 | 状态 |
|------|------|------|
| v0.1 | 核心仿真引擎 + 基础Agent | ✅ 架构设计 |
| v0.2 | 消费者Agent × 500规模仿真 | 🔨 开发中 |
| v0.3 | 竞品数据接入（懂车帝/汽车之家爬虫） | 📋 规划 |
| v0.4 | 供应链成本模型 | 📋 规划 |
| v0.5 | Web前端 + 交互式沙盘可视化 | 📋 规划 |
| v1.0 | 完整产品规划报告生成 | 📋 规划 |

---

## 🤝 致谢

- [MiroFish](https://github.com/666ghj/MiroFish) — 群体智能引擎核心架构灵感来源
- [OASIS](https://github.com/camel-ai/oasis) — 大规模Agent仿真底座
- [CAMEL-AI](https://github.com/camel-ai/camel) — 多Agent框架

---

## 📄 License

AGPL-3.0 — 开源免费，商业使用请联系作者。

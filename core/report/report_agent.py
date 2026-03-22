"""
AutoOracle — 产品规划 ReportAgent
Product Planning Report Agent

仿真结束后，ReportAgent 从模拟世界中"取证"：
- 哪些配置被消费者Agent高频提及/期待？
- 竞品的行动轨迹揭示了哪些配置军备竞赛趋势？
- 供应链成本曲线在规划周期内有哪些价格窗口？
- 综合以上，最优的产品定义、配置、定价是什么？
"""

import json
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class ConfigRecommendation:
    """单项配置建议"""
    feature_name: str
    priority: int               # 1=必须有, 2=强烈建议, 3=加分项, 4=可削减
    category: str               # 智驾/座舱/安全/空间/动力/外观
    current_status: str         # "竞品已普及" / "竞品差异化" / "行业新兴" / "独家"
    consumer_demand_score: float  # 0-1, 来自消费者Agent统计
    cost_estimate_yuan: int     # 增量成本（元）
    reasoning: str              # 为什么推荐/不推荐


@dataclass
class PricingRecommendation:
    """定价建议"""
    suggested_range: tuple[float, float]   # 建议零售价区间（万元）
    optimal_price: float                   # 最优单点（万元）
    rationale: str
    competitive_positioning: str           # 相对竞品的定价策略
    price_band_analysis: dict             # 各价格带的预期销量影响


@dataclass
class RiskScenario:
    """风险情景"""
    scenario_name: str
    probability: float          # 发生概率 0-1
    impact_severity: str        # high/medium/low
    description: str
    recommended_response: str


@dataclass
class ProductPlanningReport:
    """
    最终产品规划报告
    
    这是AutoOracle输出给产品总监/CEO的决策文件。
    """
    # 元信息
    product_name: str
    planning_horizon_months: int
    generated_at: str
    simulation_cycles: int
    confidence_score: float     # 0-1，模型置信度
    
    # 核心建议
    executive_summary: str
    recommended_positioning: str         # 推荐的产品定位
    differentiation_axis: str           # 差异化主轴（一句话）
    
    # 配置建议
    must_have_configs: list[ConfigRecommendation] = field(default_factory=list)
    nice_to_have_configs: list[ConfigRecommendation] = field(default_factory=list)
    removable_configs: list[ConfigRecommendation] = field(default_factory=list)
    
    # 定价建议
    pricing: Optional[PricingRecommendation] = None
    
    # 风险与情景
    risk_scenarios: list[RiskScenario] = field(default_factory=list)
    
    # 关键假设
    key_assumptions: list[str] = field(default_factory=list)
    
    def to_markdown(self) -> str:
        """输出Markdown格式报告"""
        lines = [
            f"# 🚗 产品规划报告：{self.product_name}",
            f"**规划周期**：{self.planning_horizon_months} 个月  |  "
            f"**生成时间**：{self.generated_at}  |  "
            f"**仿真置信度**：{self.confidence_score:.0%}",
            "",
            "---",
            "",
            "## 📋 执行摘要",
            self.executive_summary,
            "",
            "## 🎯 产品定位建议",
            f"**推荐定位**：{self.recommended_positioning}",
            f"**差异化主轴**：{self.differentiation_axis}",
            "",
            "## ✅ 必须搭载的配置（Must-Have）",
        ]
        
        for cfg in sorted(self.must_have_configs, key=lambda x: x.priority):
            lines.append(f"### {cfg.priority}. {cfg.feature_name}")
            lines.append(f"- **类别**：{cfg.category}")
            lines.append(f"- **竞争态势**：{cfg.current_status}")
            lines.append(f"- **用户需求热度**：{cfg.consumer_demand_score:.0%}")
            lines.append(f"- **增量成本**：约 {cfg.cost_estimate_yuan:,} 元")
            lines.append(f"- **建议理由**：{cfg.reasoning}")
            lines.append("")
        
        lines.append("## 💰 定价建议")
        if self.pricing:
            lines.append(
                f"**建议价格区间**：{self.pricing.suggested_range[0]:.2f} - {self.pricing.suggested_range[1]:.2f} 万元"
            )
            lines.append(f"**最优定价点**：{self.pricing.optimal_price:.2f} 万元")
            lines.append(f"**定价逻辑**：{self.pricing.rationale}")
            lines.append(f"**竞争定位**：{self.pricing.competitive_positioning}")
        lines.append("")
        
        lines.append("## ⚠️ 关键风险情景")
        for risk in self.risk_scenarios:
            lines.append(
                f"### {risk.scenario_name}（概率：{risk.probability:.0%}，影响：{risk.impact_severity}）"
            )
            lines.append(risk.description)
            lines.append(f"**应对策略**：{risk.recommended_response}")
            lines.append("")
        
        lines.append("## 📌 关键假设")
        for i, assumption in enumerate(self.key_assumptions, 1):
            lines.append(f"{i}. {assumption}")
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict:
        """序列化为字典（用于JSON存储）"""
        return {
            "product_name": self.product_name,
            "planning_horizon_months": self.planning_horizon_months,
            "generated_at": self.generated_at,
            "simulation_cycles": self.simulation_cycles,
            "confidence_score": self.confidence_score,
            "executive_summary": self.executive_summary,
            "recommended_positioning": self.recommended_positioning,
            "differentiation_axis": self.differentiation_axis,
            "must_have_configs": [
                {
                    "feature_name": c.feature_name,
                    "priority": c.priority,
                    "category": c.category,
                    "current_status": c.current_status,
                    "consumer_demand_score": c.consumer_demand_score,
                    "cost_estimate_yuan": c.cost_estimate_yuan,
                    "reasoning": c.reasoning
                } for c in self.must_have_configs
            ],
            "pricing": {
                "suggested_range": list(self.pricing.suggested_range),
                "optimal_price": self.pricing.optimal_price,
                "rationale": self.pricing.rationale,
                "competitive_positioning": self.pricing.competitive_positioning
            } if self.pricing else None,
            "risk_scenarios": [
                {
                    "scenario_name": r.scenario_name,
                    "probability": r.probability,
                    "impact_severity": r.impact_severity,
                    "description": r.description,
                    "recommended_response": r.recommended_response
                } for r in self.risk_scenarios
            ],
            "key_assumptions": self.key_assumptions
        }


class ProductPlanningReportAgent:
    """
    产品规划报告智能体
    
    在仿真结束后，从模拟世界中提取洞见，
    综合消费者Agent的需求信号、竞品Agent的行动轨迹、
    供应链成本曲线，输出结构化的产品规划建议。
    """
    
    def __init__(self, settings):
        self.settings = settings
    
    async def generate(self, query, seed, simulation_result, world) -> ProductPlanningReport:
        """
        生成产品规划报告
        
        这里调用LLM对仿真结果进行综合分析，
        LLM扮演"顶级汽车产品顾问"的角色
        """
        from core.llm_client import LLMClient
        
        client = LLMClient(self.settings)
        
        # 构建分析提示词
        analysis_prompt = self._build_analysis_prompt(query, seed, simulation_result)
        
        # 调用LLM生成结构化报告
        response = await client.complete(
            system="""你是一位顶级汽车产品规划顾问，拥有20年中国豪华车市场经验。
你擅长从市场数据和竞争分析中提炼出精准、可执行的产品定义建议。
你的建议需要做到：有理有据、量化指标、可被反驳。
请以JSON格式返回分析结果，结构严格按照要求。""",
            prompt=analysis_prompt
        )
        
        # 解析LLM输出并构建报告对象
        report_data = json.loads(response)
        return self._build_report_from_llm_output(seed, simulation_result, report_data)
    
    def _build_analysis_prompt(self, query, seed, sim_result) -> str:
        """构建发给LLM的分析提示词"""
        
        # 从仿真结果中提取关键统计
        consumer_demand_stats = sim_result.get_consumer_demand_stats()
        competitor_actions = sim_result.get_competitor_actions_summary()
        cost_projections = sim_result.get_cost_projections()
        
        return f"""
## 产品规划分析任务

**用户问题**：{query}

**目标产品**：{seed.product_name}
**规划周期**：{seed.planning_horizon_months} 个月
**目标价格带**：{seed.target_product.price_band[0]}-{seed.target_product.price_band[1]} 万元
**动力形式**：{seed.target_product.powertrain}

---

## 仿真结果摘要

### 消费者需求热度排名（来自 {sim_result.consumer_agent_count} 个消费者智能体）
{json.dumps(consumer_demand_stats, ensure_ascii=False, indent=2)}

### 竞品预测行动轨迹（未来{seed.planning_horizon_months}个月）
{json.dumps(competitor_actions, ensure_ascii=False, indent=2)}

### 关键零部件成本预测曲线
{json.dumps(cost_projections, ensure_ascii=False, indent=2)}

---

## 输出要求

请基于以上仿真数据，输出JSON格式的产品规划建议：

{{
  "executive_summary": "200字内的执行摘要",
  "recommended_positioning": "一句话产品定位",
  "differentiation_axis": "核心差异化主轴（一句话）",
  "must_have_configs": [
    {{
      "feature_name": "配置名称",
      "priority": 1,
      "category": "智驾/座舱/安全/空间/动力/外观",
      "current_status": "竞品已普及/竞品差异化/行业新兴/独家",
      "consumer_demand_score": 0.85,
      "cost_estimate_yuan": 3000,
      "reasoning": "为什么必须有这个配置"
    }}
  ],
  "pricing": {{
    "suggested_range": [45.98, 49.98],
    "optimal_price": 47.98,
    "rationale": "定价逻辑",
    "competitive_positioning": "相对竞品的定价策略"
  }},
  "risk_scenarios": [
    {{
      "scenario_name": "情景名称",
      "probability": 0.35,
      "impact_severity": "high",
      "description": "情景描述",
      "recommended_response": "应对策略"
    }}
  ],
  "key_assumptions": [
    "假设1",
    "假设2"
  ],
  "confidence_score": 0.72
}}
"""
    
    def _build_report_from_llm_output(self, seed, sim_result, data: dict) -> ProductPlanningReport:
        """从LLM输出构建报告对象"""
        must_have = [
            ConfigRecommendation(
                feature_name=c["feature_name"],
                priority=c["priority"],
                category=c["category"],
                current_status=c["current_status"],
                consumer_demand_score=c["consumer_demand_score"],
                cost_estimate_yuan=c["cost_estimate_yuan"],
                reasoning=c["reasoning"]
            ) for c in data.get("must_have_configs", [])
        ]
        
        pricing_data = data.get("pricing", {})
        pricing = PricingRecommendation(
            suggested_range=tuple(pricing_data.get("suggested_range", [45, 50])),
            optimal_price=pricing_data.get("optimal_price", 47),
            rationale=pricing_data.get("rationale", ""),
            competitive_positioning=pricing_data.get("competitive_positioning", ""),
            price_band_analysis={}
        ) if pricing_data else None
        
        risks = [
            RiskScenario(
                scenario_name=r["scenario_name"],
                probability=r["probability"],
                impact_severity=r["impact_severity"],
                description=r["description"],
                recommended_response=r["recommended_response"]
            ) for r in data.get("risk_scenarios", [])
        ]
        
        return ProductPlanningReport(
            product_name=seed.product_name,
            planning_horizon_months=seed.planning_horizon_months,
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
            simulation_cycles=sim_result.total_cycles,
            confidence_score=data.get("confidence_score", 0.65),
            executive_summary=data.get("executive_summary", ""),
            recommended_positioning=data.get("recommended_positioning", ""),
            differentiation_axis=data.get("differentiation_axis", ""),
            must_have_configs=must_have,
            pricing=pricing,
            risk_scenarios=risks,
            key_assumptions=data.get("key_assumptions", [])
        )

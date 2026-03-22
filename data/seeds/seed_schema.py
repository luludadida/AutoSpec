"""
AutoOracle — 种子数据Schema
Seed Data Schema for Automotive Product Planning

种子数据是整个仿真的"现实锚点"，定义了：
1. 目标产品（现有车型/新车规划）
2. 规划周期
3. 竞争环境
4. 关键约束
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import json


class PlanningMode(Enum):
    """规划模式"""
    EXISTING_PRODUCT = "existing"    # 现有车型迭代（如：理想L9年款升级）
    NEW_PRODUCT = "new"              # 全新车型从零定义
    COMPETITIVE_DEFENSE = "defense"  # 针对特定竞品的应对策略


class MarketSegment(Enum):
    """细分市场"""
    ECONOMY = "economy"              # 10万以下
    MAINSTREAM = "mainstream"        # 10-20万
    PREMIUM = "premium"              # 20-35万
    LUXURY = "luxury"                # 35-60万
    ULTRA_LUXURY = "ultra_luxury"    # 60万以上


@dataclass
class ProductSpec:
    """产品基础规格"""
    name: str
    price_band: tuple[float, float]    # 价格区间（万元）
    body_style: str                    # SUV/轿车/MPV/皮卡
    powertrain: str                    # 纯电/增程/插混/燃油
    target_segment: MarketSegment
    current_configs: dict = field(default_factory=dict)  # 当前配置参数
    current_sales_monthly: Optional[int] = None          # 月销量
    user_pain_points: list[str] = field(default_factory=list)


@dataclass
class CompetitorInfo:
    """竞品信息"""
    name: str
    price_band: tuple[float, float]
    key_strengths: list[str]
    known_weaknesses: list[str]
    estimated_sales_monthly: Optional[int] = None
    upcoming_refresh: Optional[str] = None  # 已知/预期的产品更新


@dataclass
class SeedData:
    """
    种子数据 - 整个仿真的输入
    
    AutoOracle会从这份数据出发，构建高保真的竞争数字世界
    """
    # 核心元信息
    product_name: str
    planning_mode: PlanningMode
    planning_horizon_months: int          # 规划周期（月）
    
    # 产品信息
    target_product: ProductSpec
    
    # 竞争格局
    primary_competitors: list[CompetitorInfo] = field(default_factory=list)
    
    # 仿真参数
    consumer_agent_count: int = 500       # 消费者智能体数量（越多越准确，越慢）
    simulation_cycles_per_month: int = 30 # 每月仿真轮次
    
    # 约束条件（可选）
    cost_ceiling_per_unit: Optional[float] = None  # 单车成本上限（万元）
    must_have_features: list[str] = field(default_factory=list)   # 必须有的配置
    cannot_have_features: list[str] = field(default_factory=list) # 不能有的配置
    
    # 品牌护城河参数
    brand_positioning: str = ""          # 品牌定位描述
    brand_taboos: list[str] = field(default_factory=list)  # 品牌禁忌（不能做的事）

    @classmethod
    def from_file(cls, path: str) -> "SeedData":
        """从JSON文件加载种子数据"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls._from_dict(data)

    @classmethod
    async def from_natural_language(cls, query: str, settings) -> "SeedData":
        """
        从自然语言查询自动提取种子数据
        
        例："理想L9一年后的产品应该搭载哪些配置，才能在市场竞争中胜出"
        → 自动识别: product=理想L9, horizon=12个月, mode=EXISTING_PRODUCT
        """
        from core.llm_client import LLMClient
        
        client = LLMClient(settings)
        
        extraction_prompt = f"""
你是一个汽车行业产品规划专家。请从以下产品规划问题中提取结构化信息，返回JSON格式。

用户问题：{query}

请提取并返回JSON（仅返回JSON，不要解释）：
{{
  "product_name": "车型名称",
  "planning_mode": "existing|new|defense",
  "planning_horizon_months": 整数,
  "target_product": {{
    "name": "产品名",
    "price_band": [最低价万元, 最高价万元],
    "body_style": "SUV|轿车|MPV|皮卡",
    "powertrain": "纯电|增程|插混|燃油",
    "target_segment": "economy|mainstream|premium|luxury|ultra_luxury"
  }},
  "primary_competitors": [
    {{"name": "竞品名", "price_band": [低, 高], "key_strengths": ["优势1"], "known_weaknesses": ["弱点1"]}}
  ],
  "brand_positioning": "品牌定位简述"
}}
"""
        result = await client.complete(extraction_prompt)
        data = json.loads(result)
        return cls._from_dict(data)
    
    @classmethod
    def _from_dict(cls, data: dict) -> "SeedData":
        """从字典构建SeedData"""
        tp = data["target_product"]
        target_product = ProductSpec(
            name=tp["name"],
            price_band=tuple(tp["price_band"]),
            body_style=tp["body_style"],
            powertrain=tp["powertrain"],
            target_segment=MarketSegment(tp["target_segment"]),
            current_configs=tp.get("current_configs", {}),
            current_sales_monthly=tp.get("current_sales_monthly"),
            user_pain_points=tp.get("user_pain_points", [])
        )
        
        competitors = [
            CompetitorInfo(
                name=c["name"],
                price_band=tuple(c["price_band"]),
                key_strengths=c.get("key_strengths", []),
                known_weaknesses=c.get("known_weaknesses", []),
                estimated_sales_monthly=c.get("estimated_sales_monthly"),
                upcoming_refresh=c.get("upcoming_refresh")
            )
            for c in data.get("primary_competitors", [])
        ]
        
        return cls(
            product_name=data["product_name"],
            planning_mode=PlanningMode(data["planning_mode"]),
            planning_horizon_months=data["planning_horizon_months"],
            target_product=target_product,
            primary_competitors=competitors,
            consumer_agent_count=data.get("consumer_agent_count", 500),
            cost_ceiling_per_unit=data.get("cost_ceiling_per_unit"),
            must_have_features=data.get("must_have_features", []),
            cannot_have_features=data.get("cannot_have_features", []),
            brand_positioning=data.get("brand_positioning", ""),
            brand_taboos=data.get("brand_taboos", [])
        )

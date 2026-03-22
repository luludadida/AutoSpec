"""
AutoOracle — 竞品智能体
Competitor Agent

模拟竞品产品经理的决策逻辑。
核心洞见：竞品不是静止的标杆，而是有策略意图的主动博弈方。
"""

import random
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class CompetitorStrategyType(Enum):
    """竞品策略类型"""
    PRICE_ATTACKER = "price_attacker"       # 价格进攻型（主动降价抢市场）
    SPEC_RACER = "spec_racer"               # 配置竞赛型（持续堆料）
    BRAND_DEFENDER = "brand_defender"       # 品牌防御型（靠品牌溢价守住份额）
    NICHE_SPECIALIST = "niche_specialist"   # 细分聚焦型（专注特定用户群）


@dataclass
class CompetitorAction:
    """竞品在某一时步采取的行动"""
    month: int
    action_type: str            # price_cut / spec_upgrade / new_trim / new_model
    description: str
    market_signal_strength: float  # 市场信号强度 0-1（影响消费者认知的力度）


@dataclass
class CompetitorAgent:
    """
    竞品智能体
    
    模拟竞品产品经理的推断决策，并在仿真中动态"发动"竞争行动。
    
    关键设计哲学：
    我们不预测竞品会做什么（那是算命），
    而是构建竞品的"行为逻辑模型"，让它在仿真中对市场信号做出合理反应。
    """
    
    brand_name: str
    product_name: str
    strategy_type: CompetitorStrategyType
    
    # 当前状态
    current_price_wan: float
    current_spec_score: float    # 0-10，综合配置得分
    market_share: float          # 在目标细分市场的份额估算
    
    # 战略参数（驱动行为决策）
    aggression_level: float = 0.5     # 进攻性 0-1
    price_flexibility: float = 0.3    # 愿意降价的幅度上限（比例）
    innovation_cadence: int = 18      # 典型产品迭代周期（月）
    
    # 已知/推断的产品路线图
    known_upcoming_actions: list[str] = field(default_factory=list)
    
    # 行动历史
    action_history: list[CompetitorAction] = field(default_factory=list)
    
    def decide_action(self, market_context: dict, month: int) -> Optional[CompetitorAction]:
        """
        基于市场信号决定是否采取行动，以及采取什么行动
        
        market_context:
        {
            "target_product_sales_trend": -0.1,  # 目标产品销量趋势
            "segment_growth_rate": 0.05,          # 细分市场增速
            "competitor_price_cuts": [...],        # 其他竞品最近的价格动作
            "consumer_sentiment_shift": {...}      # 消费者情感变化
        }
        """
        
        # 判断是否触发行动
        trigger_prob = self._calculate_action_probability(market_context, month)
        
        if random.random() > trigger_prob:
            return None  # 本月按兵不动
        
        # 决定行动类型
        return self._select_action(market_context, month)
    
    def _calculate_action_probability(self, context: dict, month: int) -> float:
        """计算本月采取行动的概率"""
        base_prob = 0.05  # 基准月度行动概率
        
        # 进攻型竞品更频繁行动
        if self.strategy_type == CompetitorStrategyType.PRICE_ATTACKER:
            base_prob *= 2.0
        elif self.strategy_type == CompetitorStrategyType.SPEC_RACER:
            base_prob *= 1.5
        
        # 临近典型迭代周期时行动概率上升
        months_since_last_action = month - max(
            [a.month for a in self.action_history], default=0
        )
        if months_since_last_action >= self.innovation_cadence * 0.8:
            base_prob *= 3.0
        
        # 市场份额下滑时防御性行动概率上升
        sales_trend = context.get("target_product_sales_trend", 0)
        if sales_trend > 0.05:  # 目标产品正在抢份额
            base_prob *= (1 + self.aggression_level)
        
        return min(base_prob, 0.8)
    
    def _select_action(self, context: dict, month: int) -> CompetitorAction:
        """选择具体行动类型"""
        
        if self.strategy_type == CompetitorStrategyType.PRICE_ATTACKER:
            # 降价优先
            price_cut_ratio = random.uniform(0.03, self.price_flexibility)
            new_price = self.current_price_wan * (1 - price_cut_ratio)
            
            action = CompetitorAction(
                month=month,
                action_type="price_cut",
                description=f"{self.product_name} 调整售价至 {new_price:.2f} 万元（降幅 {price_cut_ratio*100:.1f}%）",
                market_signal_strength=price_cut_ratio * 3  # 降价5%≈信号强度0.15
            )
            self.current_price_wan = new_price
            
        elif self.strategy_type == CompetitorStrategyType.SPEC_RACER:
            # 配置升级优先
            upgrades = random.choice([
                "全系标配城市NOA",
                "座舱芯片升级至骁龙8295",
                "新增激光雷达方案",
                "大屏升级为15.6英寸旋转屏"
            ])
            action = CompetitorAction(
                month=month,
                action_type="spec_upgrade",
                description=f"{self.product_name} 年款升级：{upgrades}",
                market_signal_strength=0.4
            )
            self.current_spec_score = min(self.current_spec_score + 0.5, 10)
            
        else:
            # 默认：小幅优化+宣传
            action = CompetitorAction(
                month=month,
                action_type="marketing_push",
                description=f"{self.product_name} 加大营销投入，强化品牌定位",
                market_signal_strength=0.2
            )
        
        self.action_history.append(action)
        return action
    
    def get_effective_spec_score(self) -> float:
        """获取当前配置得分（已含历史升级）"""
        return self.current_spec_score
    
    def predict_state_at_month(self, future_month: int) -> dict:
        """
        预测竞品在N个月后的产品状态
        （用于为消费者Agent提供"未来竞争格局"参考）
        """
        estimated_upgrades = future_month // self.innovation_cadence
        
        return {
            "brand": self.brand_name,
            "product": self.product_name,
            "estimated_price_wan": self.current_price_wan * (
                0.9 if self.strategy_type == CompetitorStrategyType.PRICE_ATTACKER 
                else 0.97
            ) ** (future_month / 12),
            "estimated_spec_score": min(
                self.current_spec_score + estimated_upgrades * 0.8, 10
            ),
            "predicted_strategy": self.strategy_type.value
        }


def build_competitor_agents_for_premium_suv() -> list[CompetitorAgent]:
    """
    构建30-50万豪华SUV细分市场的竞品智能体集合
    （理想L9所在的主要战场）
    """
    return [
        CompetitorAgent(
            brand_name="问界",
            product_name="问界M9",
            strategy_type=CompetitorStrategyType.SPEC_RACER,
            current_price_wan=46.98,
            current_spec_score=8.5,
            market_share=0.18,
            aggression_level=0.8,
            price_flexibility=0.08,
            innovation_cadence=12,
            known_upcoming_actions=["ADS 3.0全国NOA", "华为车机新版本"]
        ),
        CompetitorAgent(
            brand_name="宝马",
            product_name="宝马X5",
            strategy_type=CompetitorStrategyType.BRAND_DEFENDER,
            current_price_wan=59.99,
            current_spec_score=7.0,
            market_share=0.15,
            aggression_level=0.3,
            price_flexibility=0.15,
            innovation_cadence=36,  # 传统车企迭代慢
        ),
        CompetitorAgent(
            brand_name="蔚来",
            product_name="蔚来ES8",
            strategy_type=CompetitorStrategyType.NICHE_SPECIALIST,
            current_price_wan=54.99,
            current_spec_score=8.0,
            market_share=0.08,
            aggression_level=0.5,
            price_flexibility=0.10,
            innovation_cadence=18,
        ),
        CompetitorAgent(
            brand_name="奔驰",
            product_name="奔驰GLE",
            strategy_type=CompetitorStrategyType.BRAND_DEFENDER,
            current_price_wan=68.38,
            current_spec_score=6.5,
            market_share=0.12,
            aggression_level=0.2,
            price_flexibility=0.12,
            innovation_cadence=36,
        ),
    ]

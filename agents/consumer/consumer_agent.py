"""
AutoOracle — 消费者智能体
Consumer Agent

每个消费者Agent模拟一个真实购车决策者的心理模型：
- 有独立的需求权重体系
- 有动态的信息接触记忆
- 有可被改变的品牌认知
- 做出最终的"购买/不购买/继续等待"决策

这是整个仿真中最关键的Agent类型——
产品配置的取舍，本质上是这500个Agent效用函数的最大化。
"""

import random
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class PurchaseDecision(Enum):
    PURCHASE = "purchase"
    WAITLIST = "waitlist"    # 等等看
    REJECT = "reject"


class LifeStage(Enum):
    YOUNG_SINGLE = "young_single"        # 25-30，未婚，首购
    YOUNG_FAMILY = "young_family"        # 28-35，1孩，换购
    MATURE_FAMILY = "mature_family"      # 35-45，2孩，升级
    EMPTY_NESTER = "empty_nester"        # 45-55，子女离家，品质升级
    BUSINESS = "business"                # 企业主/高管，商务形象为主


@dataclass
class ConsumerPreferences:
    """
    消费者偏好权重（所有权重之和 = 1.0）
    这些权重定义了这个消费者"在乎什么"
    """
    # 主要维度
    intelligent_driving_weight: float = 0.0  # 智能驾驶重视程度
    in_car_experience_weight: float = 0.0    # 座舱/屏幕/娱乐系统
    space_comfort_weight: float = 0.0        # 空间舒适性
    brand_face_weight: float = 0.0           # 品牌面子/社交货币
    performance_weight: float = 0.0          # 性能（加速/操控）
    safety_weight: float = 0.0              # 安全配置
    cost_of_ownership_weight: float = 0.0   # 用车成本（油耗/电耗/保养）
    reliability_weight: float = 0.0         # 可靠性/品质
    
    def normalize(self):
        """确保权重之和为1"""
        total = sum([
            self.intelligent_driving_weight, self.in_car_experience_weight,
            self.space_comfort_weight, self.brand_face_weight,
            self.performance_weight, self.safety_weight,
            self.cost_of_ownership_weight, self.reliability_weight
        ])
        if total > 0:
            factor = 1.0 / total
            self.intelligent_driving_weight *= factor
            self.in_car_experience_weight *= factor
            self.space_comfort_weight *= factor
            self.brand_face_weight *= factor
            self.performance_weight *= factor
            self.safety_weight *= factor
            self.cost_of_ownership_weight *= factor
            self.reliability_weight *= factor


@dataclass
class ConsumerMemory:
    """消费者的动态记忆——随仿真推进而更新"""
    visited_showrooms: list[str] = field(default_factory=list)
    watched_reviews: list[str] = field(default_factory=list)    # 看过的评测/媒体内容
    received_word_of_mouth: dict = field(default_factory=dict)  # 口碑 {品牌: 情感分}
    known_events: list[str] = field(default_factory=list)       # 已知的市场事件


@dataclass 
class ConsumerAgent:
    """
    消费者智能体
    
    模拟一个处于购车决策漏斗中的消费者
    在仿真的每个时步，这个Agent会：
    1. 接收来自"媒体环境"的信息（竞品发布、价格变动、用户口碑）
    2. 更新自己的品牌认知和偏好
    3. 做出当期的购买意向决策
    """
    
    agent_id: str
    life_stage: LifeStage
    
    # 基础属性
    annual_income_wan: float        # 年收入（万元）
    city_tier: int                  # 城市线级 1-4
    current_vehicle: str            # 当前用车情况（"无车"或"品牌+车型"）
    
    # 购买意图
    consideration_set: list[str]    # 候选车型列表
    budget_ceiling_wan: float       # 预算上限（万元）
    urgency: float                  # 购车紧迫度 0-1（1=急需换车）
    
    # 偏好权重
    preferences: ConsumerPreferences
    
    # 动态记忆（随仿真更新）
    memory: ConsumerMemory = field(default_factory=ConsumerMemory)
    
    # 当前状态
    current_decision: PurchaseDecision = PurchaseDecision.WAITLIST
    current_favorite: Optional[str] = None
    patience_remaining: int = 6    # 还能等几个月（到期强制决策）
    
    def evaluate_product(self, product_attributes: dict) -> float:
        """
        计算对某款产品的效用得分
        
        product_attributes 示例：
        {
            "price_wan": 45.98,
            "noa_capability": "全国都能开",   # 智驾
            "screen_count": 3,                # 座舱
            "third_row": True,                # 空间
            "brand_tier": "premium_domestic",  # 品牌
            ...
        }
        """
        utility = 0.0
        p = self.preferences
        
        # 价格效用（超预算惩罚，越便宜越好但也要匹配身份）
        price = product_attributes.get("price_wan", 50)
        price_utility = self._price_utility(price)
        
        # 智驾效用
        noa = product_attributes.get("noa_capability", "无")
        adas_utility = {"全国都能开": 1.0, "高速+快速路": 0.6, "高速NOA": 0.4, "无": 0.0}.get(noa, 0.0)
        
        # 座舱效用
        screens = product_attributes.get("screen_count", 1)
        cabin_utility = min(screens / 3, 1.0)
        
        # 空间效用（对有2孩家庭更重要）
        has_third_row = product_attributes.get("third_row", False)
        space_utility = 1.0 if has_third_row else 0.6
        if self.life_stage == LifeStage.MATURE_FAMILY:
            space_utility = 1.0 if has_third_row else 0.2  # 两孩家庭更在意第三排
        
        # 品牌效用（面子分）
        brand_tier = product_attributes.get("brand_tier", "mainstream")
        brand_utility = {"ultra_luxury": 1.0, "luxury": 0.85, "premium_foreign": 0.8, 
                        "premium_domestic": 0.7, "mainstream": 0.5}.get(brand_tier, 0.5)
        
        # 加权求和
        utility = (
            price_utility * 0.25 +  # 价格独立权重较高
            adas_utility * p.intelligent_driving_weight +
            cabin_utility * p.in_car_experience_weight +
            space_utility * p.space_comfort_weight +
            brand_utility * p.brand_face_weight
        )
        
        # 口碑调整（来自记忆）
        brand = product_attributes.get("brand", "")
        if brand in self.memory.received_word_of_mouth:
            sentiment = self.memory.received_word_of_mouth[brand]
            utility *= (1 + sentiment * 0.1)  # 最多±10%影响
        
        return min(max(utility, 0), 1)
    
    def _price_utility(self, price_wan: float) -> float:
        """价格效用函数（倒U型）"""
        if price_wan > self.budget_ceiling_wan:
            return 0.0
        # 80%预算时效用最大
        optimal = self.budget_ceiling_wan * 0.8
        if price_wan <= optimal:
            return price_wan / optimal
        else:
            return 1.0 - (price_wan - optimal) / (self.budget_ceiling_wan - optimal) * 0.3
    
    def receive_information(self, event: dict):
        """
        接收市场信息（媒体报道、口碑、竞品发布等）
        更新动态记忆和偏好
        """
        event_type = event.get("type")
        
        if event_type == "word_of_mouth":
            brand = event["brand"]
            sentiment = event["sentiment"]  # -1 到 1
            # 口碑累积（加权平均，新信息权重更高）
            if brand in self.memory.received_word_of_mouth:
                old = self.memory.received_word_of_mouth[brand]
                self.memory.received_word_of_mouth[brand] = old * 0.7 + sentiment * 0.3
            else:
                self.memory.received_word_of_mouth[brand] = sentiment
        
        elif event_type == "price_change":
            # 价格变动可能改变考虑集
            brand = event["brand"]
            new_price = event["new_price_wan"]
            if new_price <= self.budget_ceiling_wan and brand not in self.consideration_set:
                self.consideration_set.append(brand)
        
        elif event_type == "product_launch":
            # 竞品发布新车，可能加入考虑集
            brand = event["brand"]
            price = event.get("price_wan", 999)
            if price <= self.budget_ceiling_wan:
                if brand not in self.consideration_set:
                    self.consideration_set.append(brand)


class ConsumerAgentFactory:
    """
    消费者智能体工厂
    根据目标市场自动生成代表性消费者群体
    """
    
    @staticmethod
    def generate_cohort(
        target_segment: str,
        count: int = 500,
        seed: int = 42
    ) -> list[ConsumerAgent]:
        """生成目标市场的消费者智能体群"""
        random.seed(seed)
        agents = []
        
        # 按中国汽车市场真实用户画像分配比例
        life_stage_distribution = {
            "premium": {  # 30-45万 SUV典型用户
                LifeStage.MATURE_FAMILY: 0.40,    # 40% 两孩家庭
                LifeStage.YOUNG_FAMILY: 0.25,      # 25% 年轻家庭
                LifeStage.BUSINESS: 0.20,          # 20% 商务用途
                LifeStage.EMPTY_NESTER: 0.10,      # 10% 空巢升级
                LifeStage.YOUNG_SINGLE: 0.05,      # 5% 年轻单身
            }
        }.get(target_segment, {s: 0.2 for s in LifeStage})
        
        for i in range(count):
            life_stage = random.choices(
                list(life_stage_distribution.keys()),
                weights=list(life_stage_distribution.values())
            )[0]
            
            agent = ConsumerAgentFactory._create_agent(f"consumer_{i:04d}", life_stage, target_segment)
            agents.append(agent)
        
        return agents
    
    @staticmethod
    def _create_agent(agent_id: str, life_stage: LifeStage, segment: str) -> ConsumerAgent:
        """创建单个消费者智能体"""
        
        # 按生命阶段设置偏好权重
        prefs_map = {
            LifeStage.MATURE_FAMILY: ConsumerPreferences(
                intelligent_driving_weight=0.20,
                in_car_experience_weight=0.15,
                space_comfort_weight=0.30,   # 最在意空间
                brand_face_weight=0.15,
                safety_weight=0.15,
                reliability_weight=0.05
            ),
            LifeStage.YOUNG_FAMILY: ConsumerPreferences(
                intelligent_driving_weight=0.30,  # 更在意智驾
                in_car_experience_weight=0.20,
                space_comfort_weight=0.20,
                brand_face_weight=0.10,
                safety_weight=0.15,
                reliability_weight=0.05
            ),
            LifeStage.BUSINESS: ConsumerPreferences(
                intelligent_driving_weight=0.10,
                in_car_experience_weight=0.20,
                space_comfort_weight=0.20,
                brand_face_weight=0.35,   # 最在意面子
                performance_weight=0.10,
                reliability_weight=0.05
            ),
        }
        
        prefs = prefs_map.get(life_stage, ConsumerPreferences(
            intelligent_driving_weight=0.2,
            in_car_experience_weight=0.2,
            space_comfort_weight=0.2,
            brand_face_weight=0.2,
            safety_weight=0.2
        ))
        prefs.normalize()
        
        # 按细分市场设置收入和预算
        income_range = {"premium": (40, 100), "luxury": (80, 200)}.get(segment, (20, 50))
        income = random.uniform(*income_range)
        budget = random.uniform(income * 0.6, income * 1.2)  # 预算约为收入的60%-120%
        
        return ConsumerAgent(
            agent_id=agent_id,
            life_stage=life_stage,
            annual_income_wan=round(income, 1),
            city_tier=random.choices([1, 2, 3, 4], weights=[0.4, 0.3, 0.2, 0.1])[0],
            current_vehicle=random.choice(["无车", "BBA 3系/C级", "大众途观", "本田CR-V", "比亚迪汉", "特斯拉Model 3"]),
            consideration_set=[],
            budget_ceiling_wan=round(budget, 1),
            urgency=random.uniform(0.2, 0.9),
            preferences=prefs,
            patience_remaining=random.randint(3, 12)
        )

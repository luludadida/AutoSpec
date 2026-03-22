"""
AutoOracle — Main Entry Point
汽车产品智能定义引擎

Usage:
    python main.py
    python main.py --query "理想L9一年后的产品配置规划"
    python main.py --seed data/seeds/project_phoenix.json
"""

import argparse
import asyncio
import json
from pathlib import Path
from core.simulation.engine import SimulationEngine
from core.simulation.world_builder import WorldBuilder
from core.report.report_agent import ProductPlanningReportAgent
from data.seeds.seed_schema import SeedData
from config.settings import Settings


async def run_planning_session(query: str, seed_path: str = None):
    """
    核心规划流程：
    种子数据 → 构建世界 → 多轮仿真 → 产品规划报告
    """
    settings = Settings()

    print("\n🚗 AutoOracle 产品规划引擎启动")
    print(f"📋 规划问题：{query}\n")

    # Step 1: 构建种子数据
    print("🌱 [1/4] 构建市场种子数据...")
    if seed_path:
        seed = SeedData.from_file(seed_path)
    else:
        # 从查询自动提取种子（调用LLM解析）
        seed = await SeedData.from_natural_language(query, settings)
    
    print(f"   ✓ 种子数据就绪：{seed.product_name}，规划周期 {seed.planning_horizon_months} 个月")

    # Step 2: 构建数字沙盘世界
    print("\n🏗️  [2/4] 构建竞争沙盘...")
    world = await WorldBuilder(settings).build(seed)
    print(f"   ✓ 世界构建完成：{world.consumer_count} 消费者智能体 × {world.competitor_count} 竞品智能体")
    print(f"   ✓ 市场分析区间：{world.market_segment} | 价格带：{world.price_band}")

    # Step 3: 运行时序仿真
    print(f"\n⚙️  [3/4] 启动市场博弈仿真（{seed.planning_horizon_months}个月时序推演）...")
    engine = SimulationEngine(settings)
    simulation_result = await engine.run(world, seed)
    print(f"   ✓ 仿真完成：{simulation_result.total_cycles} 轮次 | 关键事件 {len(simulation_result.key_events)} 个")

    # Step 4: 生成产品规划报告
    print("\n📊 [4/4] 生成产品规划报告...")
    report_agent = ProductPlanningReportAgent(settings)
    report = await report_agent.generate(
        query=query,
        seed=seed,
        simulation_result=simulation_result,
        world=world
    )
    
    # 输出报告
    print("\n" + "="*60)
    print("📄 产品规划报告")
    print("="*60)
    print(report.to_markdown())
    
    # 保存报告
    output_path = Path(f"outputs/report_{seed.product_name}_{seed.planning_horizon_months}m.json")
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    print(f"\n✅ 完整报告已保存至：{output_path}")
    
    return report


def main():
    parser = argparse.ArgumentParser(description="AutoOracle 汽车产品规划引擎")
    parser.add_argument("--query", type=str, help="产品规划问题（自然语言）")
    parser.add_argument("--seed", type=str, help="种子数据文件路径（JSON）")
    parser.add_argument("--web", action="store_true", help="启动Web界面")
    args = parser.parse_args()

    if args.web:
        # 启动Web服务
        from frontend.server import start_web_server
        start_web_server()
        return

    # 默认示例查询
    query = args.query or "理想L9一年后的产品应该搭载哪些配置，才能在市场竞争中胜出"
    
    asyncio.run(run_planning_session(query, args.seed))


if __name__ == "__main__":
    main()

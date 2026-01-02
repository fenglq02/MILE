import sys
import os
from database import setup_database
from miner import AgentMiner
from validator import Validator

def main():
    db_path = "mile.db"
    
    # 1. Reset and Setup Database
    if os.path.exists(db_path):
        os.remove(db_path)
    print("--- 步骤 1: 初始化 T+1 数据湖模拟 ---")
    setup_database(db_path)
    
    # 2. Run Miner
    print("\n--- 步骤 2: Agent Miner 启动，扫描业务里程碑 ---")
    miner = AgentMiner(db_path)
    candidates = miner.discover_milestones()
    print(f"发现了 {len(candidates)} 个潜在里程碑。")
    
    # 3. Validate and Show Results
    print("\n--- 步骤 3: 沙箱验证与逻辑对比 ---")
    validator = Validator(db_path)
    
    for i, candidate in enumerate(candidates, 1):
        result = validator.validate_proposal(candidate)
        if result["is_valid"]:
            print(f"\n[候选 {i}] 挖掘法则: {candidate['law']}")
            print(f"描述: {candidate['description']}")
            print(f"验证状态: ✅ 已通过统计学验证")
            print(f"验证 SQL: {candidate['sql']}")
        else:
            print(f"\n[候选 {i}] 验证失败: {result.get('error', '未知错误')}")

    print("\n--- 流程结束: 发现已就绪，等待专家审核 ---")

if __name__ == "__main__":
    main()

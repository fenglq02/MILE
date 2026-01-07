import sqlite3
import json
from metadata import METADATA
from llm_client import DeepSeekClient

class AgentMiner:
    def __init__(self, db_path="mile.db", metadata=None):
        self.db_path = db_path
        self.llm = DeepSeekClient()
        self.metadata = metadata

    def discover_milestones(self):
        """
        Rule-based discovery process:
        1. Use provided Metadata.
        2. Execute rules locally on the database.
        3. Convert results to Milestone Proposals.
        """
        if not self.metadata:
            raise ValueError("Metadata must be provided to Miner.")
            
        print(f"[Miner] 正在基于动态元数据请求 DeepSeek 生成挖掘规则...")
        rules = self.llm.generate_rules(self.metadata)
        
        print("\n--- [DEBUG] DeepSeek 返回的挖掘规则 ---")
        print(json.dumps(rules, indent=2, ensure_ascii=False))
        print("--- [DEBUG] End of Rules ---\n")
        
        milestones = []
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        print(f"[Miner] AI 生成了 {len(rules)} 条挖掘规则，开始本地扫描...")
        for rule in rules:
            try:
                cursor.execute(rule['sql'])
                rows = cursor.fetchall()
                for row in rows:
                    res_dict = dict(row)
                    milestones.append({
                        "law": rule['law'],
                        "description": res_dict.get('milestone_description', rule['description']),
                        "sql": rule['sql'] # For the validator to re-verify
                    })
            except Exception as e:
                print(f"执行规则 [{rule.get('rule_name')}] 失败: {e}")
        
        conn.close()
        return milestones

if __name__ == "__main__":
    miner = AgentMiner()
    results = miner.discover_milestones()
    for r in results:
        print(f"[{r.get('law')}] {r.get('description')}")

import os
import json
import requests

class DeepSeekClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = "https://api.deepseek.com/v1" # Hypothetical standard endpoint

    def generate_rules(self, metadata):
        """
        Sends metadata to DeepSeek to generate milestone discovery rules (SQL).
        The AI does NOT see any actual data.
        """
        if not self.api_key:
            return self._mock_rules()

        prompt = f"""
你是一个银行业务专家 AI。你的任务是根据提供的数据库元数据，精心设计【少量且高质量】的 SQL 发现规则，用于识别业务中最具影响力的里程碑。

元数据说明:
{json.dumps(metadata, indent=2, ensure_ascii=False)}

【关键要求】:
1. 环境限制：目标数据库是 **SQLite**。请确保生成的 SQL 语句语法与 SQLite 兼容。
2. 禁用高级函数：SQLite **不支持** `STDDEV`, `VAR_SAMP`, `CONCAT` (请用 `||` 代替) 等高级统计函数。如果需要计算波动，请使用 `AVG` 或简单的算术比较。
3. 数量限制：仅生成 3 到 5 条最具代表性的挖掘规则，复盖不同的挖掘法则。
4. 质量优先：忽略微小的波动，只关注具有历史突破性、显著偏离均值或结构性巨变的条目。
5. 聚焦 T+1：规则必须重点筛选当日（2026-01-01）的数据。
6. 业务价值：生成的 'milestone_description' 必须具有高度的感召力和专业感。

返回格式要求：返回一个 JSON 数组，每个元素包含：
1. law: 应用的法则（时间/比较/结构/稀缺/韧性）
2. rule_name: 规则名称
3. description: 这条规则在挖掘什么（业务逻辑）
4. sql: 一个可以在 SQLite 中执行的 SQL 语句。

示例输出格式:
[
  {{
    "law": "时间",
    "rule_name": "巅峰突破",
    "description": "寻找当日收入超过历史最高值的记录",
    "sql": "SELECT department, metric_value, '突破历史极值：' || department || '今日营收达成 ' || metric_value || '，创历史新高！' as milestone_description FROM business_data WHERE ..."
  }}
]
"""
        print("\n--- [DEBUG] 发送至 DeepSeek 的 Prompt ---")
        print(prompt)
        print("--- [DEBUG] End of Prompt ---\n")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(f"{self.base_url}/chat/completions", headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            result = json.loads(content)
            # Handle both list and nested object responses
            return result if isinstance(result, list) else result.get("rules", [])
        except Exception as e:
            print(f"DeepSeek API Error: {e}. Falling back to mock rules.")
            return self._mock_rules()

    def _mock_rules(self):
        """Mock rules for when API key is missing or calls fail."""
        return [
            {
                "law": "时间 (Temporal)",
                "rule_name": "营收破纪录分析",
                "description": "自动发掘营收创下历史新高的部门",
                "sql": """
                    SELECT b.department, b.metric_value, 
                    '【时间法则】' || b.department || '今日实现营收 ' || b.metric_value || '，成功打破该部门历史最高纪录！' as milestone_description
                    FROM business_data b
                    WHERE b.metric_name = 'Revenue' AND b.date = '2026-01-01'
                    AND b.metric_value > (
                        SELECT COALESCE(MAX(metric_value), 0) 
                        FROM business_data 
                        WHERE department = b.department AND metric_name = 'Revenue' AND date < '2026-01-01'
                    )
                """
            },
            {
                "law": "结构 (Structural)",
                "rule_name": "帕累托贡献挖掘",
                "description": "识别对总营收贡献率超过 50% 的核心部门",
                "sql": """
                    SELECT b.department, b.metric_value,
                    '【结构法则】深水区突破：' || b.department || '今日以一己之力贡献了全行 ' || ROUND(b.metric_value * 100.0 / t.total_val, 1) || '% 的营收！' as milestone_description
                    FROM business_data b, (SELECT SUM(metric_value) as total_val FROM business_data WHERE date = '2026-01-01' AND metric_name = 'Revenue') t
                    WHERE b.date = '2026-01-01' AND b.metric_name = 'Revenue'
                    AND b.metric_value > t.total_val * 0.5
                """
            }
        ]

if __name__ == "__main__":
    client = DeepSeekClient()
    print(client.generate_rules({"test": "meta"}))

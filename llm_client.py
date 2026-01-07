import os
import json
import requests

class DeepSeekClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        
        # Fallback to config.json
        if not self.api_key:
            config_path = os.path.join(os.path.dirname(__file__), "config.json")
            if os.path.exists(config_path):
                try:
                    with open(config_path, "r") as f:
                        config = json.load(f)
                        self.api_key = config.get("DEEPSEEK_API_KEY")
                except Exception as e:
                    print(f"Warning: Failed to load config.json: {e}")
                    
        self.base_url = "https://api.deepseek.com/v1"

    def generate_rules(self, metadata):
        """
        Sends metadata to DeepSeek to generate milestone discovery rules (SQL).
        The AI does NOT see any actual data.
        """
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY is not set. Cannot generate rules without API key.")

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
            print(f"DeepSeek API Error: {e}")
            raise

    def generate_metadata(self, schema_info):
        """
        Takes raw database schema and sample data, and asks AI to generate 
        semantic business metadata.
        """
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY is not set. Cannot generate metadata without API key.")

        prompt = f"""
你是一个银行数据架构师。你的任务是分析提供的数据库 Schema 和样本数据，并生成一份【结构化业务元数据】。
这份元数据将用于后续的 AI 挖掘任务。

数据库 Schema 信息:
{json.dumps(schema_info, indent=2, ensure_ascii=False)}

【生成要求】:
1. 识别核心业务表：通常是包含 metric_value 或类似数值字段的表。
2. 识别维度 (Entities)：从文本字段中提取维度，并描述其业务含义。
3. 识别指标 (Metrics)：从指标名称字段的样本中提取具体的业务指标（如营收、逾期率等）。
4. 定义属性：为每个指标定义极性 (polarity: positive/negative)、单位 (unit) 和聚合逻辑 (aggregation: sum/average)。
5. 定义规则建议：根据业务逻辑，建议 Pareto 阈值等。

返回格式必须是以下 JSON 结构:
{{
    "entities": {{
        "entity_name": {{ "description": "...", "field": "..." }}
    }},
    "metrics_properties": {{
        "Metric Name": {{ "polarity": "positive/negative", "unit": "...", "aggregation": "sum/average" }}
    }},
    "business_rules": {{ "Pareto_Threshold": 0.8, "Outlier_Sigma": 3 }}
}}
"""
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
            print("[LLM] 正在分析 Schema 并自动生成业务元数据...")
            response = requests.post(f"{self.base_url}/chat/completions", headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            print(f"Metadata Generation Error: {e}")
            raise

if __name__ == "__main__":
    client = DeepSeekClient()
    print(client.generate_rules({"test": "meta"}))

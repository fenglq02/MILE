# MILE (Milestone Intelligent Logical Engine)

MILE 是一套基于 AI Agent 技术的商业银行经营数据里程碑挖掘引擎。它旨在打破传统 KPI 考核的固化思维，通过 AI 自动扫描 T+1 数据湖，捕捉具有战略意义、破纪录或结构性突破的经营亮点。

## 核心理念：五维挖掘法则

系统核心逻辑基于以下五个维度进行里程碑捕捉：
1. **时间维度 (Temporal)**: 历史记录突破、连续增长、最快增速。
2. **比较维度 (Comparative)**: 异于同业均值或上级指标的正向偏离。
3. **结构维度 (Structural)**: 关键少数（帕累托）贡献分析。
4. **稀缺维度 (Scarcity)**: 全行唯一或首创的业务动作。
5. **韧性维度 (Resilience)**: 逆势增长或异常平衡点（如高增长下的零不良）。

## 系统架构

MILE 采用**规则化 AI 发现架构**，兼顾隐私与性能：
- **元数据中心 (Metadata Hub)**: 提供业务实体的语义描述。
- **AI 规则设计器 (DeepSeek Agent)**: 仅读取元数据，设计 SQL 挖掘模板，不接触敏感数据。
- **本地挖掘引擎 (Rule Miner)**: 在本地执行 AI 设计的规则，确保数据不出域。
- **校验沙箱 (Validator)**: 对挖掘出的里程碑进行逻辑和统计学显著性校验。

## 快速开始

### 1. 环境准备
确保已安装 Python 3.9+ 并安装依赖：
```bash
pip install requests
```

### 2. 配置 API Key
设置环境变量以启用 DeepSeek AI 能力：
```bash
export DEEPSEEK_API_KEY="your_api_key_here"
```

### 3. 运行演示
运行主程序进行自动发现：
```bash
python3 main.py
```

## 文件说明
- `main.py`: 流程编排器。
- `miner.py`: 挖掘引擎（Rule Execution Engine）。
- `llm_client.py`: 对接 DeepSeek 的 AI 客户端。
- `database.py`: 模拟 T+1 数据湖。
- `metadata.py`: 业务元数据定义。
- `validator.py`: 结论校验逻辑。

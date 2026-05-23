# 分层多智能体系统

基于 LangGraph + MCP 协议构建的分层多智能体系统，模拟公司组织架构：CEO -> 团队主管 -> 团队成员。

## 功能特性

- **任务分解**：CEO 将用户需求拆解为具体子任务
- **并行执行**：技术团队、开发团队、商业团队、内容团队并行工作
- **智能汇总**：自动汇总各团队成果生成最终报告
- **MCP 工具支持**：支持文件读写、代码搜索、文本分析等工具

## 系统架构

```
用户输入
    ↓
  CEO（任务分解）
    ↓
┌────────┬────────┬────────┬────────┐
│ 技术   │ 开发   │ 商业   │ 内容   │
│ 团队   │ 团队   │ 团队   │ 团队   │
└────────┴────────┴────────┴────────┘
    ↓
  CEO（报告汇总）
    ↓
 最终报告
```

## 快速开始

### 环境要求

- Python 3.10+
- 环境变量配置（见 .env 文件）

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd SystemTeam
```

2. **创建虚拟环境**
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**

创建 `.env` 文件：
```env
ZHIPUAI_API_KEY=your-api-key
LLM_MODEL=glm-4-flash
LLM_TEMPERATURE=0.5
```

### 使用方法

#### 方式一：交互式模式
```bash
python main.py
```

#### 方式二：命令行工具
```bash
# 执行单个任务
python my-agent-skill/scripts/execute_task.py "开发一个图书管理系统"

# 执行任务并保存报告
python my-agent-skill/scripts/execute_task.py "设计电商网站" --output report.md

# 批量执行任务
python my-agent-skill/scripts/execute_task.py --batch "任务1" "任务2" --output-dir results
```

#### 方式三：Web 界面
```bash
python app.py
```
然后访问 http://localhost:5000

## API 接口

### POST /api/process

处理用户请求，返回项目方案报告

**请求体**：
```json
{
    "user_input": "用户的需求描述"
}
```

**响应**：
```json
{
    "success": true,
    "final_report": "生成的项目方案报告",
    "task_breakdown": {...},
    "tech_team_result": "...",
    "dev_team_result": "...",
    "business_team_result": "...",
    "content_team_result": "..."
}
```

## 项目结构

```
SystemTeam/
├── main.py              # 主程序入口
├── mcp_tools.py         # MCP 工具集
├── app.py               # Flask Web 应用
├── demo.py              # 演示脚本
├── .env                 # 环境变量配置
├── requirements.txt     # 依赖列表
└── my-agent-skill/
    └── scripts/
        └── execute_task.py  # 任务执行脚本
```

## 配置说明

| 环境变量 | 说明 | 默认值 |
|---------|------|-------|
| ZHIPUAI_API_KEY | 智谱 AI API Key | 必须配置 |
| LLM_MODEL | 模型名称 | glm-4-flash |
| LLM_TEMPERATURE | 温度参数 | 0.5 |

## 许可证

MIT License
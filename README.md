# 🤖 AI 聊天机器人

基于阿里云 DashScope（通义千问）大模型的命令行聊天机器人，支持多轮对话记忆、自定义人设和对话历史管理。

## ✨ 特性

- **多轮对话记忆** — 自动维护对话上下文，模型"记得"聊过的内容
- **自定义人设** — 通过 system prompt 设定 AI 的角色、语气和知识范围
- **内置命令** — `/exit` 退出、`/clear` 重置、`/history` 查看历史
- **对话回滚** — 请求失败时自动回滚用户消息，保持上下文干净
- **安全设计** — API 密钥通过环境变量管理，不会泄露到代码仓库

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests
```

### 2. 获取 API 密钥

前往 [阿里云 DashScope 控制台](https://dashscope.aliyuncs.com/) 注册并获取 API Key。

### 3. 配置环境变量

```bash
# Linux / macOS
export DASHSCOPE_API_KEY="sk-你的密钥"

# Windows (PowerShell)
$env:DASHSCOPE_API_KEY="sk-你的密钥"

# Windows (CMD)
set DASHSCOPE_API_KEY=sk-你的密钥
```

### 4. 运行

```bash
python robot.py
```

## 📖 使用方法

### 聊天命令

| 命令 | 功能 |
|------|------|
| 直接输入文字 | 发送消息给 AI |
| `/exit` | 退出程序 |
| `/clear` | 清空对话历史（保留人设），开启新话题 |
| `/history` | 查看当前对话历史摘要和 token 估算 |

### 运行效果

```
=======================================================
  🤖 AI 聊天机器人
  模型: qwen-turbo
  命令: /exit 退出  |  /clear 清空历史  |  /history 查看历史
=======================================================

🧑 你: 什么是递归？
🤖 AI: 递归是一种编程技巧，指函数调用自身来解决问题...

🧑 你: 给我写个例子
🤖 AI: 好的，基于你刚才问的递归，这里有一个经典示例...  ← 模型记得上文

🧑 你: /history
📜 对话历史 (共 5 条消息, 约 380 tokens):
  0. [系统] 你是叫小红，是一名一年级学生
  1. [你] 什么是递归？
  2. [AI] 递归是一种编程技巧，指函数调用自身来解决问题...
  3. [你] 给我写个例子
  4. [AI] 好的，基于你刚才问的递归...

🧑 你: /clear
✅ 对话历史已清空，上下文已重置

🧑 你: /exit
👋 再见！
```

## ⚙️ 自定义配置

修改 `robot.py` 中 `main()` 函数的配置变量：

```python
MODEL = "qwen-turbo"                              # 可换成 qwen-plus、qwen-max 等
SYSTEM_PROMPT = "你是叫小红，是一名一年级学生"     # 自定义 AI 人设
```

### 人设示例

```python
# 技术专家
SYSTEM_PROMPT = "你是一位资深 Python 工程师，回答简洁专业，附带代码示例"

# 英语老师
SYSTEM_PROMPT = "你是一名英语老师，用中英双语回答，纠正用户的语法错误"

# 客服助手
SYSTEM_PROMPT = "你是一名电商客服，态度热情耐心，主动询问用户需求"
```

## 📁 项目结构

```
.
├── robot.py          # 命令行聊天机器人（主程序）
├── API.py            # 最简 API 调用示例（单次问答）
├── .env.example      # 环境变量配置模板
├── .gitignore        # Git 忽略规则
└── README.md         # 本文件
```

## 🔧 代码结构

```
robot.py
├── call_llm()       # 核心：调用 DashScope API，返回回复
├── class ChatBot    # 聊天机器人：维护消息历史、提供 chat/clear/history
└── main()           # 交互主循环：读取输入 → 调度命令 → 调用模型
```

`call_llm` 是一个通用函数，可以直接在其它项目中使用：

```python
from robot import call_llm

messages = [
    {"role": "system", "content": "你是一个翻译助手"},
    {"role": "user", "content": "把这段话翻译成英文：今天天气真好"}
]
reply = call_llm(messages)
print(reply)
```

## 📝 可用模型

| 模型 | 特点 |
|------|------|
| `qwen-turbo` | 速度快，成本低，适合日常对话 |
| `qwen-plus` | 效果与速度均衡 |
| `qwen-max` | 最强效果，复杂推理 |
| `qwen-turbo-latest` | turbo 最新版本 |

## 📄 License

MIT

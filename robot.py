import requests
import os


# ============================================================
# 核心：调用大模型 API
# ============================================================
def call_llm(messages, model="qwen-turbo", api_key=None, timeout=60):
    """
    调用大模型 API，返回回复文本。

    Args:
        messages:  完整的对话历史列表 [{"role": "...", "content": "..."}, ...]
        model:     模型名称
        api_key:   API 密钥，默认从环境变量 DASHSCOPE_API_KEY 读取
        timeout:   请求超时秒数

    Returns:
        模型回复的文本内容
    """
    if api_key is None:
        api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise ValueError("api_key 不能为空，请设置环境变量 DASHSCOPE_API_KEY 或直接传入")

    # 不使用系统代理直连阿里云（DashScope 是国内服务，走代理反而连不上）
    session = requests.Session()
    session.trust_env = False
    response = session.post(
        "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"model": model, "messages": messages},
        timeout=timeout,
    )
    response.raise_for_status()

    result = response.json()
    try:
        return result["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise ValueError(f"API 返回格式异常: {result}") from e


# ============================================================
# 聊天机器人
# ============================================================
class ChatBot:
    """一个带有对话历史记忆的命令行聊天机器人。"""

    def __init__(self, api_key, model="qwen-turbo", system_prompt=None):
        self.api_key = api_key
        self.model = model
        # 对话历史：system prompt 始终在第一位
        self.messages = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})

    def chat(self, user_input):
        """发送用户消息，返回模型回复。同时更新对话历史。"""
        self.messages.append({"role": "user", "content": user_input})
        reply = call_llm(self.messages, model=self.model, api_key=self.api_key)
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def clear_history(self):
        """清空对话历史，只保留 system prompt。"""
        system_msg = self.messages[0] if self.messages and self.messages[0]["role"] == "system" else None
        self.messages = [system_msg] if system_msg else []

    def estimate_tokens(self):
        """粗略估算当前历史占用的 token 数（中文按 1 字 ≈ 1.5 token，英文按 4 字 ≈ 1 token）。"""
        total_chars = sum(len(msg["content"]) for msg in self.messages)
        return int(total_chars * 1.2)  # 粗略上浮 20%

    def show_history(self):
        """打印对话历史摘要。"""
        if not self.messages:
            print("  （空）")
            return
        for i, msg in enumerate(self.messages):
            role_map = {"system": "系统", "user": "你", "assistant": "AI"}
            role = role_map.get(msg["role"], msg["role"])
            content = msg["content"]
            # 长消息截断显示
            preview = content[:100] + "…" if len(content) > 100 else content
            print(f"  {i}. [{role}] {preview}")


# ============================================================
# 交互主循环
# ============================================================
def main():
    # ---- 配置 ----
    API_KEY = os.getenv("DASHSCOPE_API_KEY")   # 从环境变量读取，不硬编码密钥
    MODEL = "qwen-turbo"
    SYSTEM_PROMPT = "你是叫小红，是一名一年级学生"

    # ---- 初始化 ----
    bot = ChatBot(api_key=API_KEY, model=MODEL, system_prompt=SYSTEM_PROMPT)

    print("=" * 55)
    print("  🤖 AI 聊天机器人")
    print(f"  模型: {MODEL}")
    print("  命令: /exit 退出  |  /clear 清空历史  |  /history 查看历史")
    print("=" * 55)

    # ---- 主循环 ----
    while True:
        try:
            user_input = input("\n🧑 你: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 再见！")
            break

        # 空输入 → 跳过
        if not user_input:
            continue

        # ---- 内置命令 ----
        cmd = user_input.lower()

        if cmd == "/exit":
            print("👋 再见！")
            break

        if cmd == "/clear":
            bot.clear_history()
            print("✅ 对话历史已清空，上下文已重置")
            continue

        if cmd == "/history":
            print("\n📜 对话历史 (共 {} 条消息, 约 {} tokens):".format(
                len(bot.messages), bot.estimate_tokens()))
            bot.show_history()
            continue

        # ---- 调用模型 ----
        try:
            print("🤖 AI: ", end="", flush=True)
            reply = bot.chat(user_input)
            print(reply)

        except requests.exceptions.Timeout:
            print("\n❌ 请求超时，请稍后重试")
            # 回滚：移除刚刚添加的用户消息（chat 方法已添加，但请求失败）
            bot.messages.pop()
        except requests.exceptions.ConnectionError:
            print("\n❌ 网络连接失败，请检查网络")
            bot.messages.pop()
        except Exception as e:
            print(f"\n❌ 出错: {e}")
            bot.messages.pop()


if __name__ == "__main__":
    main()

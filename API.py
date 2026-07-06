import os
import requests

# 你的API密钥（从阿里云DashScope控制台获取）
API_KEY = os.getenv("DASHSCOPE_API_KEY")  # 从环境变量读取，不硬编码密钥

url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "qwen-turbo",
    "messages": [
        {"role": "user", "content": "用Python写一个冒泡排序"}
    ]
}

response = requests.post(url, headers=headers, json=payload)

if response.status_code == 200:
    result = response.json()
    print(result["choices"][0]["message"]["content"])
else:
    print(f"错误：{response.status_code}")
    print(response.text)
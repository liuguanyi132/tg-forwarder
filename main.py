import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# 读取环境变量
API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
SESSION_STRING = os.environ.get("SESSION_STRING")
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK")
PORT = int(os.environ.get("PORT", 8080))

TARGET_CHAT_TITLE = "熬鹰书友会"
# 精准锁定「熬鹰交易信号推送」话题 ID
TARGET_TOPIC_ID = 926111

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)

def push_to_feishu(text):
    payload = {
        "msg_type": "text",
        "content": {"text": f"【熬鹰交易信号推送】\n\n{text}"}
    }
    try:
        requests.post(FEISHU_WEBHOOK, json=payload, timeout=10)
    except Exception as e:
        print(f"推送异常: {e}")

@client.on(events.NewMessage)
async def handler(event):
    chat = await event.get_chat()
    chat_title = getattr(chat, "title", "")

    # 1. 确认来自目标主群
    if TARGET_CHAT_TITLE in chat_title:
        # 获取当前消息归属的话题 ID
        reply_header = getattr(event.message, "reply_to", None)
        current_topic_id = getattr(reply_header, "reply_to_top_id", None) or getattr(reply_header, "reply_to_msg_id", None)
        
        # 2. 只有 ID 完全匹配该信号话题时才转发
        if current_topic_id == TARGET_TOPIC_ID:
            text = event.raw_text
            if text:
                print(f"[精准命中信号] 正在推送到飞书: {text[:20]}...")
                push_to_feishu(text)
        else:
            # 其它聊天、闲聊话题全部忽略
            pass

# Render 保活端口
class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"TG Forwarder OK")

def start_web_server():
    server = HTTPServer(("0.0.0.0", PORT), SimpleHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=start_web_server, daemon=True).start()
    print("熬鹰交易信号专属监听已启动...")
    client.start()
    client.run_until_disconnected()

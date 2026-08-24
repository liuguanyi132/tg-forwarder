import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# 1. 读取环境变量
API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
SESSION_STRING = os.environ.get("SESSION_STRING")
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK")
PORT = int(os.environ.get("PORT", 8080))

TARGET_CHAT_TITLE = "熬鹰书友会"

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
    if TARGET_CHAT_TITLE in chat_title:
        text = event.raw_text
        if text:
            print(f"捕获到新推送: {text[:25]}...")
            push_to_feishu(text)

# 简易 HTTP 服务，满足 Render Free 实例健康检查
class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"TG Forwarder is Running OK")

def start_web_server():
    server = HTTPServer(("0.0.0.0", PORT), SimpleHandler)
    server.serve_forever()

if __name__ == "__main__":
    print("正在启动健康检查 Web 服务...")
    threading.Thread(target=start_web_server, daemon=True).start()
    
    print("交易信号专用监控已启动...")
    client.start()
    client.run_until_disconnected()

import os
import requests
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# 读取云端环境变量
API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
SESSION_STRING = os.environ.get("SESSION_STRING")
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK")

TARGET_CHAT_TITLE = "熬鹰书友会"

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


def push_to_feishu(text):
  payload = {
      "msg_type": "text",
      "content": {"text": f"【熬鹰交易信号推送】\n\n{text}"},
  }
  try:
    requests.post(FEISHU_WEBHOOK, json=payload, timeout=10)
  except Exception as e:
    print(f"推送异常: {e}")


@client.on(events.NewMessage)
async def handler(event):
  chat = await event.get_chat()
  chat_title = getattr(chat, "title", "")

  # 1. 确认来自目标大群
  if TARGET_CHAT_TITLE in chat_title:
    # 2. 判断是否属于论坛子话题
    # 在 Telegram 论坛话题中，reply_to_msg_id 为话题的顶层 ID，或者可以通过 event.message 捕获
    text = event.raw_text
    if text:
      # 直接推送该群组的消息
      print(f"捕获到新推送: {text[:25]}...")
      push_to_feishu(text)


print("交易信号专用监控已启动...")
client.start()
client.run_until_disconnected()

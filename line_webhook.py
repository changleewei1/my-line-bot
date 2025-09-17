# -*- coding: utf-8 -*-
import os
from flask import Flask, request, abort

# 引入 LINE Bot SDK v3
from linebot.v3 import WebhookHandler
from linebot.v3.messaging import (
    Configuration, ApiClient, MessagingApi,
    ReplyMessageRequest, TextMessage
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent
from linebot.v3.exceptions import InvalidSignatureError

# Flask 初始化
app = Flask(__name__)

# 從環境變數讀取 LINE Channel Token/Secret
ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET")

if not ACCESS_TOKEN or not CHANNEL_SECRET:
    raise RuntimeError("❌ 請先設定 LINE_CHANNEL_ACCESS_TOKEN 與 LINE_CHANNEL_SECRET 環境變數")

# LINE Bot SDK 初始化
configuration = Configuration(access_token=ACCESS_TOKEN)
handler = WebhookHandler(CHANNEL_SECRET)


@app.route("/callback", methods=["POST"])
def callback():
    """LINE Webhook 入口"""
    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)

    return "OK"


# 處理收到的訊息
@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    user_msg = event.message.text
    print(f"➡️ 收到訊息: {user_msg} / userId={event.source.user_id}")

    with ApiClient(configuration) as api_client:
        MessagingApi(api_client).reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[
                    TextMessage(text=f"你剛剛說：{user_msg}"),
                    TextMessage(text=f"你的 userId 是：{event.source.user_id}")
                ]
            )
        )


# ✅ Render/Heroku 會用 gunicorn 啟動，不會直接跑這裡
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    print(f"✅ Flask 伺服器啟動中... port={port}")
    app.run(host="0.0.0.0", port=port)
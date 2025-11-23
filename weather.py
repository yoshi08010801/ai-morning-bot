#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import subprocess
import requests
import re
from datetime import datetime
from pathlib import Path
from typing import Dict


# ========================
#  .env を読み込む
# ========================
def load_env(path: str = ".env") -> None:
    env_path = Path(path)
    if not env_path.is_file():
        return
    with env_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key, value)


load_env()

LINE_USER_ID = os.environ.get("LINE_USER_ID")          # .env から
CHANNEL_ACCESS_TOKEN = os.environ.get("LINE_ACCESS_TOKEN")
LOCATION = os.environ.get("LOCATION", "Nara")
MODEL_PATH = os.environ.get("MODEL_PATH")


# ========================
#  天気取得 (wttr.in)
# ========================
def get_weather(location: str) -> str:
    """'Nara: 🌤 +11°C' みたいな1行を返す"""
    url = f"https://wttr.in/{location}?format=3"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        raw = resp.text.strip()
        # 念のため location: 以降だけ抜き出す
        m = re.search(r"^([^:]+):\s*(.+)$", raw)
        if m:
            return f"{m.group(1)}: {m.group(2)}"
        return raw
    except Exception as e:
        print("Weather API error:", repr(e))
        return f"{location}: ⚠️ 天気情報を取得できませんでした"


# ========================
#  ローカル LLM でひと言生成
# ========================
def get_ai_message(weather_line: str) -> str:
    """Llama.cpp(Qwen2.5) で短い励ましの言葉を生成"""
    if not MODEL_PATH:
        # モデルパスが無いときのデフォルト
        return "今日は気持ちを大切にしたいですね。あなたのペースで進んでいきましょう🌱"

    prompt = (
        "user\n"
        "あなたは優しい日本語のAIアシスタントです。\n"
        f"天気: 「{weather_line}」\n"
        "今日の気分に合う短い励ましの言葉をください。\n"
        "最後に🌱を1つつけてください。\n"
        "assistant\n"
    )

    cmd = [
        "/data/data/com.termux/files/home/llama.cpp/build/bin/llama-cli",
        "-m",
        MODEL_PATH,
        "-n",
        "80",
        "--no-warmup",
        "--simple-io",
        "-p",
        prompt,
    ]

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=40
        )
        if result.returncode != 0:
            print("AI error (returncode):", result.returncode, result.stderr)
            raise RuntimeError("llama-cli failed")

        text = result.stdout.strip()
        # 先頭の "assistant" などをざっくり削る
        text = re.sub(r"^assistant\s*", "", text).strip()
        if not text:
            raise RuntimeError("empty ai result")

        return text

    except Exception as e:
        print("AI error:", repr(e))
        # LINE にはきれいな日本語だけ送る
        return "今日は少しうまくいかなかったけど、大丈夫。焦らず進もうね 🌱"


# ========================
#  LINE 送信
# ========================
def send_line_message(text: str) -> None:
    if not LINE_USER_ID or not CHANNEL_ACCESS_TOKEN:
        print("LINE_USER_ID / LINE_ACCESS_TOKEN が設定されていません")
        return

    headers = {
        "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    body: Dict = {
        "to": LINE_USER_ID,
        "messages": [
            {
                "type": "text",
                "text": text,
            }
        ],
    }

    resp = requests.post(
        "https://api.line.me/v2/bot/message/push",
        headers=headers,
        data=json.dumps(body),
        timeout=10,
    )
    print("LINE status:", resp.status_code, resp.text)


# ========================
#  メイン処理
# ========================
def main() -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    weather_line = get_weather(LOCATION)
    ai_message = get_ai_message(weather_line)

    # ★ ここで 1 メッセージに全部まとめる
    message = (
        f"{now}\n"
        f"{weather_line}\n\n"
        "🤖 今日のひとこと:\n"
        f"{ai_message}"
    )

    send_line_message(message)


if __name__ == "__main__":
    main()

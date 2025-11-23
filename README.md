# AI Morning Bot

A simple Python automation bot that sends a daily LINE message with weather information and a short motivational sentence. Designed to run in Termux on Android.

---

## Features

- Fetches weather using `wttr.in`
- Sends LINE message via LINE Messaging API
- Optional: generates a short message using a local LLM via `llama.cpp`
- Supports automatic scheduling with cron

---

## Requirements

- Termux (Android)
- Python 3
- LINE Access Token
- (Optional) Local LLM model file

---

## Installation

Clone the repository:

```bash
git clone https://github.com/yoshi08010801/ai-morning-bot.git
cd ai-morning-bot
```

Install required packages:

```bash
pkg install python termux-api git
pip install -r requirements.txt
```

---

## Environment Variables

1. Create `.env` file:

```bash
cp .env.example .env
```

2. Edit `.env`:

```
LINE_USER_ID=
LINE_ACCESS_TOKEN=
LOCATION=Nara
MODEL_PATH=/data/data/com.termux/files/home/llama.cpp/models/qwen2.5-0.5b-instruct-q4_k_m.gguf
```

`.env` is already ignored through `.gitignore`.

---

## Run Manually

```bash
python3 weather.py
```

---

## Enable Daily Automation via Cron

Open the cron editor:

```bash
crontab -e
```

Add this line to run the bot every day at 20:00:

```
0 20 * * * cd ~/ai-morning-bot && python3 weather.py >> ~/ai-morning-bot/weather_log.txt 2>&1
```

---

## Project Structure

```
ai-morning-bot/
│── weather.py
│── .env.example
│── .env (ignored)
│── README.md
│── weather_log.txt
│── .gitignore
```

---

## Author

Yoshi K

---

<details>
<summary><strong>日本語説明（クリックで開く）</strong></summary>

このツールは、Android（Termux）上で動くシンプルな自動化スクリプトです。  
毎日 LINE へメッセージを送信し、天気情報や一言コメントを受け取れます。

- Python で動作
- 天気は `wttr.in` から取得
- LINE Messaging API を使用して送信
- 必要に応じてローカル AI モデル（LLM）で文章生成
- cron を使って自動実行可能

`.env` にトークンなどを分離することで安全に管理でき、GitHub に公開しても問題ない構成です。

</details>

---

## License

MIT License

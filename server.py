"""
履歴書作成AIツール - ローカルサーバー
======================================
起動方法:
  1. pip install flask requests
  2. 環境変数にAPIキーをセット:
       Windows: set ANTHROPIC_API_KEY=sk-ant-xxxxxxxx
       Mac/Linux: export ANTHROPIC_API_KEY=sk-ant-xxxxxxxx
  3. python server.py
  4. ブラウザで http://localhost:5000 を開く
     (同じWi-Fi内のスマホからは http://<このPCのIPアドレス>:5000 でアクセス可能)
"""

import os
import json
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="static")

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CLAUDE_API_URL = "https://api.anthropic.com/v1/messages"

SYSTEM_PROMPT = """あなたは優秀な就職支援アドバイザーです。
ユーザーから提供された情報をもとに、採用担当者の目に留まる「自己PR」と「志望動機」を作成してください。

出力ルール:
1. 自己PR（300文字程度）と志望動機（300文字程度）をそれぞれ作成してください。
2. スマートフォンの画面でも読みやすいよう、適度に改行を入れてください。
3. 専門用語や難しい言葉は使わず、丁寧で分かりやすいビジネス表現（〜です、〜ます調）にしてください。
4. 提供された情報が短い場合でも、一般的な職業訓練生の強みを活かしてポジティブな文章に補正してください。

出力フォーマット（必ずこの形式で出力してください）:
■ 自己PR
（ここに文章）

■ 志望動機
（ここに文章）"""


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/generate", methods=["POST"])
def generate():
    if not ANTHROPIC_API_KEY:
        return jsonify({"error": "APIキーが設定されていません。server.pyの起動前に ANTHROPIC_API_KEY を環境変数にセットしてください。"}), 500

    data = request.get_json()
    personality = data.get("personality", "").strip()
    experience = data.get("experience", "").strip()
    company = data.get("company", "").strip()

    if not personality or not experience or not company:
        return jsonify({"error": "すべての項目を入力してください。"}), 400

    user_message = f"""以下の情報をもとに、履歴書用の自己PRと志望動機を作成してください。

・性格や強み: {personality}
・これまでの職務経歴: {experience}
・応募したい企業の特徴: {company}"""

    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": "claude-haiku-4-5-20251001",
        "max_tokens": 1024,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": user_message}],
    }

    try:
        resp = requests.post(CLAUDE_API_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        result = resp.json()
        text = result["content"][0]["text"]
        return jsonify({"result": text})
    except requests.exceptions.Timeout:
        return jsonify({"error": "タイムアウトしました。もう一度お試しください。"}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"APIエラー: {str(e)}"}), 500


if __name__ == "__main__":
    if not ANTHROPIC_API_KEY:
        print("警告: ANTHROPIC_API_KEY が設定されていません。")
        print("  Windows: set ANTHROPIC_API_KEY=sk-ant-xxxxxxxx")
        print("  Mac/Linux: export ANTHROPIC_API_KEY=sk-ant-xxxxxxxx")
    print("サーバー起動中... http://localhost:5000")
    print("同じWi-Fi内のスマホからはこのPCのIPアドレスでアクセスしてください。")
    app.run(host="0.0.0.0", port=5000, debug=False)

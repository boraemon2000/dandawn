#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LM Studio ローカルサーバー（http://localhost:1234/v1）連携クエリスクリプト
=========================================================================
LM Studioでモデルをロードし、左メニュー「Developer / Local Server」で
サーバーを起動（Start Server）した状態で実行すると、
『だんドーン』のナレッジを自動注入してローカルLLMに対話質問できます。

【使い方】
  python3 scripts/query_lmstudio.py "川路利良と西郷隆盛の関係性について教えて"
  python3 scripts/query_lmstudio.py --interactive
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_PATH = os.path.join(BASE_DIR, "for_lmstudio", "dandawn_knowledge_base_compact.md")
SYS_PROMPT_PATH = os.path.join(BASE_DIR, "for_lmstudio", "dandawn_system_prompt.txt")

LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"


def load_context():
    sys_prompt = ""
    kb_text = ""
    if os.path.exists(SYS_PROMPT_PATH):
        with open(SYS_PROMPT_PATH, "r", encoding="utf-8") as f:
            sys_prompt = f.read().strip()
    if os.path.exists(KB_PATH):
        with open(KB_PATH, "r", encoding="utf-8") as f:
            kb_text = f.read().strip()
    
    full_system = f"{sys_prompt}\n\n【参考ナレッジベース】\n{kb_text}"
    return full_system


def query_lmstudio(question, full_system):
    headers = {"Content-Type": "application/json"}
    payload = {
        "messages": [
            {"role": "system", "content": full_system},
            {"role": "user", "content": question}
        ],
        "temperature": 0.4,
        "max_tokens": 1500,
        "stream": False
    }

    req = urllib.request.Request(
        LM_STUDIO_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            answer = data["choices"][0]["message"]["content"]
            return answer
    except urllib.error.URLError as e:
        print(f"\n❌ LM Studioへの接続に失敗しました: {e}")
        print("💡 LM Studioアプリを起動し、左メニュー「Developer / Local Server」で『Start Server』ボタンを押してください（ポート1234）。\n")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Query local LM Studio with Dandawn knowledge base")
    parser.add_argument("question", nargs="?", help="Question to ask the local model")
    parser.add_argument("--interactive", "-i", action="store_true", help="Start interactive chat loop")
    args = parser.parse_args()

    full_system = load_context()

    if args.interactive:
        print("=" * 60)
        print("🤖 『だんドーン』× LM Studio ローカル対話セッション開始")
        print("（終了するには 'exit' または 'quit' と入力してください）")
        print("=" * 60)
        while True:
            try:
                q = input("\n質問 > ").strip()
                if not q:
                    continue
                if q.lower() in ("exit", "quit", "q"):
                    break
                print("\n思考中 (LM Studio)...\n")
                ans = query_lmstudio(q, full_system)
                print(f"回答:\n{ans}\n")
            except KeyboardInterrupt:
                break
    else:
        q = args.question or "『だんドーン』の作品概要と、読者が最も熱狂しているポイントを3つ教えてください。"
        print(f"質問: {q}\n")
        print("思考中 (LM Studio)...\n")
        ans = query_lmstudio(q, full_system)
        print(f"回答:\n{ans}\n")


if __name__ == "__main__":
    main()

"""
spec_update.py（複数プロジェクト対応版）

変更された ai-notes/ を検出し、同じプロジェクトの docs/ を更新する。
projects/{project-name}/ai-notes/ → projects/{project-name}/docs/
"""

import os
import json
import subprocess
from google import genai

SECTION_MAP = {
    "01_overview.md":       "プロジェクト概要（目的・対象ユーザー・背景）",
    "02_architecture.md":   "アーキテクチャ（システム構成・コンポーネント関係）",
    "03_tech-stack.md":     "技術スタック（使用技術・ライブラリ・バージョン・選定理由）",
    "04_sequence.md":       "シーケンス図（処理フロー・API呼び出し順序）",
    "05_user-stories.md":   "ユーザーストーリー（機能要件・MVP/v2）",
    "06_non-functional.md": "非機能要件（パフォーマンス・コスト・可用性）",
    "07_security.md":       "セキュリティ（認証・認可・データ保護・暗号化）",
    "08_data-flow.md":      "データフロー（データの流れ・境界・保存削除ポリシー）",
    "09_system-prompt.md":  "システムプロンプト（AIプロンプト設計・レビュー基準）",
    "10_operations.md":     "運用手順（日常フロー・障害対応・メンテナンス）",
    "11_env-vars.md":       "環境変数（変数名・説明・デフォルト値）",
    "99_misc.md":           "未分類・TODO・検討事項",
}

def get_changed_ai_notes():
    """変更されたai-notesファイルを取得し、プロジェクトごとにグループ化"""
    base_ref = os.environ.get("BASE_REF", "HEAD~1")
    diff_target = f"origin/{base_ref}" if base_ref != "HEAD~1" else "HEAD~1"
    result = subprocess.run(
        ["git", "diff", diff_target, "--name-only"],
        capture_output=True, text=True
    )
    changed = [
        f for f in result.stdout.strip().split("\n")
        if "/ai-notes/" in f and f.endswith(".md") and "README" not in f
    ]

    # プロジェクトごとにグループ化
    # projects/contract-review/ai-notes/dev-log.md
    # → { "contract-review": ["projects/contract-review/ai-notes/dev-log.md"] }
    projects = {}
    for fpath in changed:
        parts = fpath.split("/")
        if len(parts) >= 3 and parts[0] == "projects":
            project = parts[1]
            projects.setdefault(project, []).append(fpath)
    return projects

def read_docs(project_name):
    docs_dir = f"projects/{project_name}/docs"
    docs = {}
    for fname in SECTION_MAP:
        path = os.path.join(docs_dir, fname)
        if os.path.exists(path):
            with open(path, "r") as f:
                docs[fname] = f.read()
        else:
            docs[fname] = ""
    return docs

def update_docs_with_gemini(notes_content, docs, project_name):
    client = genai.Client()

    section_descriptions = "\n".join(
        [f"- {fname}: {desc}" for fname, desc in SECTION_MAP.items()]
    )
    docs_summary = "\n".join(
        [f"=== {fname} ===\n{content[:300]}\n" for fname, content in docs.items()]
    )

    prompt = f"""
あなたは技術仕様書の自動更新アシスタントです。
プロジェクト名: {project_name}

## タスク
以下の開発メモを読み取り、適切な仕様書セクションに追記する内容をJSONで返してください。

## セクション一覧
{section_descriptions}

## 既存の仕様書（各ファイルの先頭300文字）
{docs_summary}

## 今回の開発メモ
{notes_content}

## 出力形式（JSONのみ。説明文・コードブロック不要）
{{
  "updates": [
    {{
      "file": "03_tech-stack.md",
      "content": "追記するMarkdown（<!-- ai-notes自動追記: YYYY-MM-DD -->コメント付き）"
    }}
  ]
}}

## ルール
- 1つのメモが複数セクションに関係する場合は複数エントリを返す
- どのセクションにも当てはまらない場合は 99_misc.md に追記
- 文体は仕様書調（箇条書き or 表）に変換
- 口語・曖昧表現は削除または断定形に変換
- コードや設定値はコードブロックで囲む
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    result = json.loads(response.text)
    return result.get("updates", [])

def apply_updates(updates, project_name):
    docs_dir = f"projects/{project_name}/docs"
    for update in updates:
        fname = update["file"]
        content = update["content"]
        path = os.path.join(docs_dir, fname)
        os.makedirs(docs_dir, exist_ok=True)
        with open(path, "a") as f:
            f.write(f"\n\n{content}\n")
        print(f"  ✅ {project_name}/docs/{fname} を更新")

def main():
    changed_projects = get_changed_ai_notes()
    if not changed_projects:
        print("ai-notes に変更なし。スキップ。")
        return

    for project_name, files in changed_projects.items():
        print(f"\n📁 プロジェクト: {project_name}")
        all_notes = ""
        for fpath in files:
            with open(fpath, "r") as f:
                all_notes += f"\n\n### {fpath}\n{f.read()}"

        docs = read_docs(project_name)
        updates = update_docs_with_gemini(all_notes, docs, project_name)
        apply_updates(updates, project_name)

if __name__ == "__main__":
    main()

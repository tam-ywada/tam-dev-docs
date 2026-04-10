# TAM 開発仕様書

MkDocs + Cloudflare Pages で公開している社内向け技術仕様書リポジトリです。

## デプロイフロー

Cloudflare Pages の GitHub 連携により、main ブランチへの push を検知して自動でビルド・デプロイされます。

### 仕様書の更新手順

1. 作業ブランチを作成し、`projects/*/ai-notes/` を編集して PR を作成
2. GitHub Actions（spec-writer-bot）が `ai-notes/` の内容から仕様書（`docs/`）を自動生成し、PR ブランチに push
3. PR 画面で Bot による更新内容とコンフリクトがないことを確認
4. main にマージ
5. Cloudflare Pages が本番デプロイを自動実行

### 手動で docs を編集する場合

1. 作業ブランチを作成し、`projects/*/docs/` を直接編集して PR を作成
2. PR 画面で確認後、main にマージ
3. Cloudflare Pages が本番デプロイを自動実行

## 必要な GitHub Secrets

| Secret | 用途 |
|---|---|
| `GEMINI_API_KEY` | spec-update ワークフローで Gemini API を使用 |

## ローカルでのプレビュー

```bash
pip install -r requirements.txt
mkdocs serve
```

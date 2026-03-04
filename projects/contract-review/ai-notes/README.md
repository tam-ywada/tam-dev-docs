# ai-notes の書き方

ここに書いたメモは、GitHub Actionsが自動的に `docs/` の仕様書に反映します。

## タグ一覧（任意）

| タグ | 反映先ファイル |
|---|---|
| `#tech` | 03_tech-stack.md |
| `#arch` | 02_architecture.md |
| `#security` | 07_security.md |
| `#ops` | 10_operations.md |
| `#env` | 11_env-vars.md |
| `#ux` | 05_user-stories.md |
| `#perf` | 06_non-functional.md |
| `#prompt` | 09_system-prompt.md |
| `#todo` | 99_misc.md |

タグなしでも文脈から自動判別します。

## 書き方の例

```markdown
## 2026-03-15

#tech
- Pythonのバージョンを3.11に決定
- 理由：Cloud Functionsの推奨バージョンに合わせるため

#env
- TIMEOUT_SECONDS を追加（デフォルト値：300）
```

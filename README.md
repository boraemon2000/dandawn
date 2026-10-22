# 『だんドーン』徹底調査・言及エビデンス解析データベース v2.0

講談社『モーニング』連載・泰三子先生（歴史監修：下豊留佳奈氏）による『だんドーン』（2023年6月15日連載開始〜現在）について、**媒体（サイト）ごとの厳密な分別**、**2023年6月リリース以降のSNS（主にX / 旧Twitter）言及の網羅**、**アカウント属性・ポジネガ感情・人気と改善点の根拠（エビデンス）解析**、および **LLMトークン消費ゼロでいつでも最新化できる自動更新スクリプト体制** を統合したデータベースです。

---

## 🚀 1. いつでも最新情報に更新する方法（0トークン更新体制）

### 方法A：ワンコマンド自動更新（推奨・トークン消費ゼロ）
ターミナルで以下のコマンドを実行するだけで、公開API（note検索API・ニュースRSS等）および [`inbox/`](file:///Users/NakazonoShingo/dandawn/inbox/README_INBOX.md) フォルダ内の新規データを **0トークン（ルールベース辞書＋正規表現）** で自動解析し、SQLite・JSON・全CSV/TSV・Webビューア（`index.html`）を一括更新します。

```bash
./update_all.sh
```

### 方法B：X（旧Twitter）検索結果や追加レビューの0トークン取り込み
1. ブラウザで検索したXのポストやレビュー本文を [`inbox/`](file:///Users/NakazonoShingo/dandawn/inbox/README_INBOX.md) フォルダに `.txt` または `.json` で保存して `./update_all.sh` を実行する。
2. または、Webビューア [`index.html`](file:///Users/NakazonoShingo/dandawn/index.html) の上部にある **「⚡ クイック0トークン解析＆レコード追加」** ボックスに貼り付けるとその場で属性・感情・根拠タグを自動判定して表に追加し、そのままTSVコピー／CSVダウンロードできます。

### 方法C：AIで大量データを深掘りしたい場合の「トークン約88%削減ファイル」
[`data/llm_compact_batch.txt`](file:///Users/NakazonoShingo/dandawn/data/llm_compact_batch.txt) に、HTMLタグやJSON構文をすべて削ぎ落とした **1行1レコードの超圧縮テキスト** が自動生成されます。AIに読ませる際はこのファイルを渡すことでトークン消費を最小限に抑えられます。

---

## 📊 2. スプレッドシート用 CSV / TSV ファイル一覧（`csv/` フォルダ）
すべてExcel・Numbers・Googleスプレッドシートで文字化けしない **BOM付きUTF-8形式** です。

| ファイル名（CSV / TSV） | 収録件数 | 内容・特徴 |
| :--- | :--- | :--- |
| **[02_all_mentions_and_reviews_by_source.csv](file:///Users/NakazonoShingo/dandawn/csv/02_all_mentions_and_reviews_by_source.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/02_all_mentions_and_reviews_by_source.tsv)** | **100件** | **【中核】媒体別・時系列 個別言及＆レビュー統合DB（2023年6月〜2026年10月）**<br>複数サイトの曖昧な合算を排除し、1レコード＝1言及元（サイト名・投稿日・投稿者/Xアカウント・アカウント属性・対象巻話・ポジネガ感情・人気根拠タグ・改善点根拠タグ・引用要約・正確なURL）を厳密に記録。 |
| **[08_sns_x_mentions_since_202306.csv](file:///Users/NakazonoShingo/dandawn/csv/08_sns_x_mentions_since_202306.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/08_sns_x_mentions_since_202306.tsv)** | **30件** | **【SNS特化】2023年6月連載開始以降のX（旧Twitter）・Togetter・アプリコメント言及DB**<br>連載開始日の西南戦争プロローグ衝撃、島﨑信長オール薩摩弁PVバズ、仙巌園展、八月十八日の政変（神アイドル孝明帝）大バズ、春画ネタ万バズ、『さがドーン』書店3時間完売、最新125話『禁門の変』実況まで時系列で収録。 |
| **[09_evidence_matrix_popularity_and_improvements.csv](file:///Users/NakazonoShingo/dandawn/csv/09_evidence_matrix_popularity_and_improvements.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/09_evidence_matrix_popularity_and_improvements.tsv)** | **13軸** | **【根拠マトリクス】人気の根拠（POP-01〜07）× 改善点・課題の根拠（IMP-01〜06）逆引き表**<br>それぞれの主張が「どの媒体の、何件の、どのレコードID（URL）によって裏付けられているか」と「今後の活用・改善アクション示唆」を体系化。 |
| **[01_characters_comparison.csv](file:///Users/NakazonoShingo/dandawn/csv/01_characters_comparison.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/01_characters_comparison.tsv)** | **23組** | **登場人物 × 史実・元ネタ比較マスタ（35名超）** |
| **[03_platform_ratings.csv](file:///Users/NakazonoShingo/dandawn/csv/03_platform_ratings.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/03_platform_ratings.tsv)** | **7媒体** | **主要7大電子書籍・レビューサイト評価集計** |
| **[04_volumes.csv](file:///Users/NakazonoShingo/dandawn/csv/04_volumes.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/04_volumes.tsv)** | **14巻分** | **単行本全12巻＋未収録13巻相当＋公式スピンオフ『さがドーン』一覧** |
| **[05_episodes_all125.csv](file:///Users/NakazonoShingo/dandawn/csv/05_episodes_all125.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/05_episodes_all125.tsv)** | **126話分** | **第一話〜第百二十五話＋番外長州編 サブタイトル完全リスト** |
| **[06_historical_events_comparison.csv](file:///Users/NakazonoShingo/dandawn/csv/06_historical_events_comparison.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/06_historical_events_comparison.tsv)** | **8事件** | **幕末主要イベント × 『だんドーン』独自解釈（泰三子史観）比較表** |
| **[07_interviews_and_media.csv](file:///Users/NakazonoShingo/dandawn/csv/07_interviews_and_media.csv)** / **[.tsv](file:///Users/NakazonoShingo/dandawn/csv/07_interviews_and_media.tsv)** | **5企画** | **作者インタビュー・制作秘話・公式コラボ企画一覧** |

---

## 🗄️ 3. プログラム＆データベースファイル一覧
- **Webビューア**: [`index.html`](file:///Users/NakazonoShingo/dandawn/index.html)
- **0トークン収集・解析・更新パイプライン**: [`scripts/update_pipeline.py`](file:///Users/NakazonoShingo/dandawn/scripts/update_pipeline.py)
- **マスタDBビルダー**: [`scripts/build_database.py`](file:///Users/NakazonoShingo/dandawn/scripts/build_database.py)
- **Webビューア生成器**: [`scripts/generate_web_viewer.py`](file:///Users/NakazonoShingo/dandawn/scripts/generate_web_viewer.py)
- **SQLiteデータベース**: [`data/dandawn.sqlite`](file:///Users/NakazonoShingo/dandawn/data/dandawn.sqlite)
- **同期ステータス・内訳ログ**: [`data/sync_state.json`](file:///Users/NakazonoShingo/dandawn/data/sync_state.json)

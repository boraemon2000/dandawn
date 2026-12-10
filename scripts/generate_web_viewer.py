#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
『だんドーン』総合データベース Webビューア＆エビデンス解析ダッシュボード生成スクリプト v2.0
- 媒体別（X / 読書メーター / Amazon / ブクログ / シーモア / 楽天 / note / はてな等）厳密フィルタ
- アカウント属性・感情極性（ポジネガ）・人気/改善点の根拠（エビデンス）逆引き機能
- ブラウザ上で新規Xポストやレビューを貼り付けて0トークン自動判定できるクイック解析器内蔵
- 全テーブルのワンクリック TSVコピー（スプレッドシート貼付用）＆ CSVダウンロード（Excel対応）
"""

import json
import os

BASE_DIR = "/Users/NakazonoShingo/dandawn"
DB_JSON_PATH = os.path.join(BASE_DIR, "data", "dandawn_master_db.json")
OUTPUT_HTML_PATH = os.path.join(BASE_DIR, "index.html")

with open(DB_JSON_PATH, "r", encoding="utf-8") as f:
    master_db = json.load(f)

db_json_str = json.dumps(master_db, ensure_ascii=False)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>『だんドーン』徹底調査・言及エビデンス解析データベース v2.0</title>
  <style>
    :root {
      --bg-main: #0b0f17;
      --bg-card: #151d2a;
      --bg-card-hover: #1e293b;
      --bg-panel: #111823;
      --text-main: #f1f5f9;
      --text-muted: #94a3b8;
      --accent-crimson: #e11d48;
      --accent-gold: #f59e0b;
      --accent-blue: #38bdf8;
      --accent-emerald: #10b981;
      --accent-purple: #a855f7;
      --border-subtle: #293548;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Yu Gothic", "Meiryo", system-ui, -apple-system, sans-serif;
      background-color: var(--bg-main);
      color: var(--text-main);
      line-height: 1.6;
      padding-bottom: 60px;
    }
    a { color: var(--accent-blue); text-decoration: none; }
    a:hover { text-decoration: underline; }

    /* Hero Header */
    .hero {
      background: linear-gradient(135deg, #1e1b4b 0%, #31102f 55%, #0b0f17 100%);
      border-bottom: 2px solid var(--accent-crimson);
      padding: 24px;
    }
    .hero-inner { max-width: 1460px; margin: 0 auto; }
    .badge-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
    .badge {
      display: inline-block;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      background: rgba(225, 29, 72, 0.2);
      color: #fda4af;
      border: 1px solid rgba(225, 29, 72, 0.45);
      white-space: nowrap;
    }
    .badge.gold { background: rgba(245, 158, 11, 0.18); color: #fde68a; border-color: rgba(245, 158, 11, 0.45); }
    .badge.blue { background: rgba(56, 189, 248, 0.15); color: #bae6fd; border-color: rgba(56, 189, 248, 0.4); }
    .badge.emerald { background: rgba(16, 185, 129, 0.16); color: #6ee7b7; border-color: rgba(16, 185, 129, 0.45); }
    .badge.purple { background: rgba(168, 85, 247, 0.16); color: #d8b4fe; border-color: rgba(168, 85, 247, 0.45); }
    .hero h1 { font-size: 26px; font-weight: 800; margin-bottom: 6px; }
    .hero p.subtitle { color: #cbd5e1; font-size: 13.5px; margin-bottom: 16px; }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 12px;
    }
    .stat-card {
      background: rgba(11, 15, 23, 0.72);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 12px 16px;
    }
    .stat-label { font-size: 11.5px; color: var(--text-muted); }
    .stat-value { font-size: 21px; font-weight: 800; color: var(--accent-gold); margin-top: 2px; }
    .stat-sub { font-size: 11px; color: #94a3b8; }

    /* Container & Tabs */
    .container { max-width: 1460px; margin: 0 auto; padding: 18px 24px; }
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      border-bottom: 1px solid var(--border-subtle);
      padding-bottom: 12px;
      margin-bottom: 18px;
    }
    .tab-btn {
      background: var(--bg-card);
      color: var(--text-main);
      border: 1px solid var(--border-subtle);
      padding: 9px 15px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 700;
      transition: all 0.15s;
    }
    .tab-btn:hover { background: var(--bg-card-hover); border-color: var(--accent-gold); }
    .tab-btn.active {
      background: var(--accent-crimson);
      border-color: var(--accent-crimson);
      color: #fff;
      box-shadow: 0 4px 14px rgba(225, 29, 72, 0.35);
    }

    /* Toolbars */
    .toolbar {
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 12px 16px;
      margin-bottom: 16px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      justify-content: space-between;
    }
    .filter-group { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; flex: 1; }
    .input-search, .select-filter {
      background: var(--bg-card);
      color: var(--text-main);
      border: 1px solid var(--border-subtle);
      border-radius: 6px;
      padding: 7px 11px;
      font-size: 12.5px;
    }
    .input-search { min-width: 240px; }
    .export-group { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .btn-action {
      background: #1e293b;
      color: #f8fafc;
      border: 1px solid #475569;
      border-radius: 6px;
      padding: 7px 12px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.15s;
    }
    .btn-action:hover { background: #334155; border-color: var(--accent-blue); }
    .btn-action.primary { background: rgba(16, 185, 129, 0.18); border-color: var(--accent-emerald); color: #6ee7b7; }
    .btn-action.gold { background: rgba(245, 158, 11, 0.18); border-color: var(--accent-gold); color: #fde68a; }

    .tab-section { display: none; }
    .tab-section.active { display: block; }

    /* Tables */
    .table-wrap {
      overflow-x: auto;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
    }
    table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
    th, td {
      border-bottom: 1px solid #243044;
      padding: 10px 11px;
      text-align: left;
      vertical-align: top;
    }
    th {
      background: #0f1623;
      color: var(--accent-gold);
      font-weight: 700;
      position: sticky;
      top: 0;
      white-space: nowrap;
    }
    tr:hover td { background: rgba(255, 255, 255, 0.025); }

    /* Cards for Characters */
    .cards-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
      gap: 16px;
    }
    .char-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 9px;
    }
    .char-header { border-bottom: 1px solid #293548; padding-bottom: 8px; }
    .char-title-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
    .char-name { font-size: 17px; font-weight: 800; color: #fff; }
    .char-reading { font-size: 11.5px; color: var(--text-muted); }
    .char-sub { font-size: 12px; color: var(--accent-gold); margin-top: 2px; font-weight: 600; }
    .box-section {
      background: rgba(11, 15, 23, 0.6);
      border-left: 3px solid var(--accent-blue);
      padding: 8px 11px;
      border-radius: 0 6px 6px 0;
      font-size: 12.5px;
    }
    .box-section.gag { border-left-color: var(--accent-gold); }
    .box-section.serious { border-left-color: var(--accent-crimson); }
    .box-section.history { border-left-color: var(--accent-emerald); }
    .box-section.fate { border-left-color: var(--accent-purple); }
    .box-label { font-size: 11px; font-weight: 800; margin-bottom: 2px; display: block; color: #cbd5e1; }

    /* Quick 0-token Add Box */
    .quick-add-box {
      background: var(--bg-panel);
      border: 1px dashed var(--accent-emerald);
      border-radius: 10px;
      padding: 14px 16px;
      margin-bottom: 18px;
    }
    .quick-add-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 8px;
      margin-top: 8px;
    }

    /* Heat Timeline & Hiatus Visualization */
    .heat-kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px;
      margin-bottom: 18px;
    }
    .heat-chart-box {
      background: var(--bg-panel);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 18px;
    }
    .heat-bars-wrap {
      display: flex;
      align-items: flex-end;
      gap: 2px;
      height: 190px;
      padding: 20px 6px 8px 6px;
      overflow-x: auto;
      background: rgba(11, 15, 23, 0.75);
      border: 1px solid #1e293b;
      border-radius: 8px;
    }
    .heat-bar-col {
      flex: 1 0 5px;
      min-width: 5px;
      display: flex;
      flex-direction: column;
      justify-content: flex-end;
      align-items: center;
      height: 100%;
      cursor: pointer;
      position: relative;
    }
    .heat-bar-col:hover .heat-bar {
      filter: brightness(1.35);
      outline: 1px solid #fff;
    }
    .heat-bar {
      width: 100%;
      border-radius: 2px 2px 0 0;
      transition: height 0.15s;
    }
    .week-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(56px, 1fr));
      gap: 5px;
      margin-top: 10px;
    }
    .week-cell {
      border-radius: 6px;
      padding: 5px 4px;
      font-size: 10.5px;
      text-align: center;
      cursor: pointer;
      border: 1px solid rgba(255,255,255,0.1);
      transition: transform 0.1s, border-color 0.1s;
    }
    .week-cell:hover {
      transform: translateY(-2px);
      border-color: #fff;
    }
    .legend-row {
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      font-size: 12px;
      color: #cbd5e1;
      margin-bottom: 10px;
    }
    .legend-dot {
      display: inline-block;
      width: 11px;
      height: 11px;
      border-radius: 3px;
      margin-right: 5px;
      vertical-align: middle;
    }

    #toast {
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #065f46;
      color: #ecfdf5;
      border: 1px solid #10b981;
      padding: 12px 20px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 700;
      box-shadow: 0 10px 25px rgba(0,0,0,0.5);
      display: none;
      z-index: 9999;
    }

    /* Password Auth Gate Modal */
    #auth-gate-modal {
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: rgba(11, 15, 23, 0.96);
      backdrop-filter: blur(12px);
      display: flex;
      justify-content: center;
      align-items: center;
      z-index: 100000;
      padding: 16px;
    }
    .auth-card {
      background: #151d2a;
      border: 1px solid var(--accent-gold);
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8), 0 0 30px rgba(245, 158, 11, 0.15);
      border-radius: 16px;
      width: 100%;
      max-width: 440px;
      padding: 32px 28px;
      text-align: center;
      animation: authPop 0.25s ease-out;
    }
    @keyframes authPop {
      from { transform: scale(0.95); opacity: 0; }
      to { transform: scale(1); opacity: 1; }
    }
    .auth-input {
      width: 100%;
      background: #0b0f17;
      border: 1px solid #334155;
      color: #fff;
      padding: 12px 16px;
      border-radius: 8px;
      font-size: 15px;
      margin-top: 16px;
      margin-bottom: 12px;
      text-align: center;
      letter-spacing: 2px;
      outline: none;
      transition: border-color 0.2s, box-shadow 0.2s;
    }
    .auth-input:focus {
      border-color: var(--accent-gold);
      box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.25);
    }
    .auth-btn {
      width: 100%;
      background: linear-gradient(135deg, #e11d48, #be123c);
      color: #fff;
      border: none;
      padding: 12px 20px;
      border-radius: 8px;
      font-size: 14.5px;
      font-weight: 700;
      cursor: pointer;
      transition: filter 0.15s, transform 0.1s;
    }
    .auth-btn:hover { filter: brightness(1.15); }
    .auth-btn:active { transform: scale(0.98); }
    .auth-error {
      color: #fda4af;
      font-size: 12.5px;
      margin-top: 10px;
      display: none;
    }
  </style>
</head>
<body>

  <!-- Password Gate Overlay -->
  <div id="auth-gate-modal">
    <div class="auth-card">
      <div style="font-size:38px;margin-bottom:8px;">🔒</div>
      <span class="badge gold" style="font-size:11px;padding:3px 10px;">仲間内・関係者限定アクセス</span>
      <h2 style="font-size:20px;font-weight:800;color:#fff;margin:12px 0 6px 0;">『だんドーン』統合分析データベース</h2>
      <p style="font-size:12.5px;color:#94a3b8;line-height:1.5;">
        本ツールは閲覧用の合言葉（パスワード）が設定されています。<br>共有された合言葉を入力して入館してください。
      </p>
      <form onsubmit="handleAuthSubmit(event)">
        <input type="password" id="auth-pwd-input" class="auth-input" placeholder="合言葉を入力" autofocus autocomplete="current-password" />
        <button type="submit" class="auth-btn">認証して入館する ➔</button>
      </form>
      <div id="auth-error" class="auth-error">❌ 合言葉が違います。もう一度お確かめください。</div>
      <div style="font-size:11px;color:#64748b;margin-top:16px;">
        ※一度認証に成功すると、次回以降はこのブラウザで自動入館できます。
      </div>
    </div>
  </div>

  <header class="hero">
    <div class="hero-inner">
      <div class="badge-row" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <span class="badge">2023年6月連載開始〜最新話（全183週）完全網羅</span>
          <span class="badge gold">1レコード＝1言及元（媒体別・URL・日付・属性・ポジネガ厳密管理）</span>
          <span class="badge emerald">週次・時期別「熱量＆休載」可視化タイムライン搭載</span>
        </div>
        <button onclick="lockDashboard()" style="background:#1e293b;color:#94a3b8;border:1px solid #334155;padding:4px 10px;border-radius:6px;font-size:11.5px;cursor:pointer;display:inline-flex;align-items:center;gap:4px;" title="画面をロックしてパスワード入力画面に戻ります">
          🔒 再ロック
        </button>
      </div>
      <h1>『だんドーン』徹底調査・言及エビデンス＆週次熱量データベース v3.2</h1>
      <p class="subtitle">
        2023年6月『モーニング』連載開始からの全183週（本編掲載・計画休載・合併号・スピンオフ『さがドーン』集中連載）の熱量推移と、16媒体別の個別言及・史実比較を完全統合。すべての表をワンクリックでTSVコピー／CSV出力できます。
      </p>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">個別言及・レビュー収録数</div>
          <div class="stat-value" id="stat-total-mentions">131件（全件URL・出典付）</div>
          <div class="stat-sub">2023年6月リリース以降・媒体別厳密分別</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">連載全183週 × 15時期の熱量追跡</div>
          <div class="stat-value">本編132週 / 休載・特編51週</div>
          <div class="stat-sub">休載イラスト・単行本連動・休載明け反動まで可視化</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">人気の根拠 × 改善点の根拠</div>
          <div class="stat-value">人気7軸 / 課題6軸</div>
          <div class="stat-sub">言及レコードIDと1対多で完全紐づけ</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">最終パイプライン更新日時</div>
          <div class="stat-value" style="font-size:16px;" id="stat-last-updated">-</div>
          <div class="stat-sub">コマンド <code>./update_all.sh</code> でいつでも最新化</div>
        </div>
      </div>
    </div>
  </header>

  <main class="container">
    <div class="tabs">
      <button class="tab-btn active" onclick="switchTab('tab-heat', this)">🔥 0. 週次・時期別 熱量＆休載タイムライン（全183週）</button>
      <button class="tab-btn" onclick="switchTab('tab-readers', this)">👥 1. 読者ペルソナ・読者層＆心理変容ファンネル分析DB</button>
      <button class="tab-btn" onclick="switchTab('tab-mentions', this)">💬 2. 媒体別・SNS(X)言及＆ポジネガ解析DB</button>
      <button class="tab-btn" onclick="switchTab('tab-evidence', this)">📊 3. 人気＆改善点の根拠（エビデンス）マトリクス</button>
      <button class="tab-btn" onclick="switchTab('tab-characters', this)">⚔️ 4. 登場人物 × 史実・元ネタ比較DB</button>
      <button class="tab-btn" onclick="switchTab('tab-history', this)">📜 5. 幕末事件 × 泰三子史観DB</button>
      <button class="tab-btn" onclick="switchTab('tab-volumes', this)">📚 6. 単行本（全13巻＋さがドーン）＆全131話DB</button>
      <button class="tab-btn" onclick="switchTab('tab-media', this)">🎤 7. インタビュー・コラボ＆自動更新ガイド</button>
    </div>

    <!-- ===================================================================== -->
    <!-- TAB 0: WEEKLY & PERIOD HEAT TIMELINE + HIATUS VISUALIZATION           -->
    <!-- ===================================================================== -->
    <section id="tab-heat" class="tab-section active">
      <div class="heat-kpi-grid">
        <div class="stat-card">
          <div class="stat-label">💬 全期間 累計総言及数（2023.06〜2026.12 最新）</div>
          <div class="stat-value" style="color:var(--accent-gold);" id="kpi-total-mentions">1,491,168 件</div>
          <div class="stat-sub">X(旧Twitter)ポスト・電子書店レビュー・書評・Web記事総計</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">🚀 最大週間言及数（全183週中の最高ピーク）</div>
          <div class="stat-value" style="color:#f43f5e;" id="kpi-peak-mentions">39,200 件/週</div>
          <div class="stat-sub">W179: 第128話「坂本龍馬という男」配信＋Xトレンド入り週</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">📕 単行本発売週 平均言及数（第13巻 12/22発売）</div>
          <div class="stat-value" style="color:#eab308;" id="kpi-volume-mentions">24,500 件/週</div>
          <div class="stat-sub">新刊発売とPV公開・書店フェアが重なり通常週の約4.5倍に急増</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">🟢 本編掲載週（132週）平均熱量＆言及数</div>
          <div class="stat-value" style="color:#10b981;" id="kpi-pub-heat">平均 80.7 pt</div>
          <div class="stat-sub" id="kpi-pub-sub">週平均 7,120 件（木曜0時のDAYS・Xリアタイ実況が牽引）</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">🟠 本編休載×『さがドーン』集中連載（5週）</div>
          <div class="stat-value" style="color:#f97316;" id="kpi-saga-heat">平均 94.0 pt</div>
          <div class="stat-sub" id="kpi-saga-sub">週平均 26,400 件（佐賀駅書店3時間完売で全国ニュース化）</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">🚀 休載明け再開週の反動スパイク効果</div>
          <div class="stat-value" style="color:#38bdf8;" id="kpi-rebound-heat">+5.6 pt / +26%</div>
          <div class="stat-sub">休載明け本編再開時に読者の飢餓感で言及数が平均+26%急増</div>
        </div>
      </div>

      <!-- Interactive Chart with Mode Switch -->
      <div class="heat-chart-box">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
          <div>
            <strong style="font-size:16px;color:#fff;" id="chart-main-title">💬 週次言及数（件数ボリューム）推移チャート</strong>
            <span style="font-size:12px;color:#94a3b8;margin-left:8px;" id="chart-sub-title">（バーの高さ＝週次推定言及数 / 最大39,200件）</span>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <button id="btn-chart-mentions" class="btn-action primary" onclick="setChartMode('mentions')">💬 週次言及数（件数）</button>
            <button id="btn-chart-heat" class="btn-action" onclick="setChartMode('heat')">🔥 熱量スコア (0-100)</button>
            <button id="btn-chart-monthly" class="btn-action" onclick="setChartMode('monthly')">📅 月別言及数 (43ヶ月)</button>
            <button id="btn-chart-cum" class="btn-action" onclick="setChartMode('cumulative')">📈 累計言及数推移</button>
          </div>
        </div>
        <div class="legend-row" id="chart-legend-row" style="margin-bottom:8px;">
          <span><i class="legend-dot" style="background:#10b981;"></i>🟢 本編掲載 (131週)</span>
          <span><i class="legend-dot" style="background:#a855f7;"></i>🟣 番外長州編 (1週)</span>
          <span><i class="legend-dot" style="background:#f97316;"></i>🟠 本編休載・『さがドーン』連載 (5週)</span>
          <span><i class="legend-dot" style="background:#eab308;"></i>🟡 休載（単行本連動・取材・休載イラスト: 32週）</span>
          <span><i class="legend-dot" style="background:#64748b;"></i>⚪ 合併号休刊 (14週)</span>
        </div>
        <div id="heat-bars-container" class="heat-bars-wrap"></div>
        <div id="chart-axis-labels" style="display:flex;justify-content:space-between;font-size:11px;color:#94a3b8;margin-top:4px;padding:0 4px;">
          <span>2023.06 (新連載 2.6万件)</span>
          <span>2024.01 (2巻PV 3.5万件)</span>
          <span>2024.07 (4巻・桜田門 2.1万件)</span>
          <span>2025.02 (寺田屋事件 3.2万件)</span>
          <span>2025.11 (八月十八日 3.0万件)</span>
          <span>2026.05 (さがドーン 3.3万件)</span>
          <span>2026.08 (12巻発売 3.5万件)</span>
          <span>2026.10 (48号表紙・終幕 3.7万件)</span>
          <span>2026.11 (龍馬＆勝海舟 3.9万件)</span>
          <span>2026.12 (極秘命令 3.1万件)</span>
        </div>
        <div id="selected-week-box" style="margin-top:12px;background:#0b0f17;border:1px solid var(--accent-gold);border-radius:8px;padding:12px 16px;font-size:13px;">
          上のグラフのバーをクリックすると、その週の「推定言及件数・内訳」「掲載話／休載理由」「単行本・イベント連動」がここに詳しく表示されます。
        </div>
      </div>

      <!-- 15 Periods (Story Arcs) Summary Table -->
      <div class="toolbar">
        <div class="filter-group">
          <strong style="color:var(--accent-gold);">📊 時期・シリーズ章（全15フェーズ）別の言及総数・熱量＆休載率サマリー</strong>
          <span style="font-size:12px;color:#94a3b8;">（章をクリックすると下の週次テーブルをその時期で絞り込みます）</span>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('period_heat', 'tsv_copy')">📋 時期別サマリーをTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('period_heat', 'csv_download')">⬇ 時期別CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap" style="margin-bottom:22px;">
        <table>
          <thead>
            <tr>
              <th>時期ID</th>
              <th>時期・シリーズ章（アーク）</th>
              <th>期間</th>
              <th>週数内訳（掲載 / 休載 / 休載率）</th>
              <th>期間総言及数 (件)</th>
              <th>週平均言及数 (件/週)</th>
              <th>期間平均熱量</th>
              <th>掲載週平均 vs 休載週平均</th>
              <th>最大瞬間風速（ピーク週＆バズ契機）</th>
              <th>時期別の熱量推移・休載運用の特徴</th>
            </tr>
          </thead>
          <tbody id="period-heat-tbody"></tbody>
        </table>
      </div>

      <!-- Monthly Mentions & Growth Summary Table (43 Months) -->
      <div class="toolbar">
        <div class="filter-group">
          <strong style="color:var(--accent-blue);">📅 月別言及数＆累計推移サマリー（2023年6月〜2026年12月：全43ヶ月）</strong>
          <span style="font-size:12px;color:#94a3b8;">（月をクリックするとその月の週次データに絞り込みます）</span>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('monthly_mentions', 'tsv_copy')">📋 月別サマリーをTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('monthly_mentions', 'csv_download')">⬇ 月別CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap" style="margin-bottom:22px;">
        <table>
          <thead>
            <tr>
              <th>年月</th>
              <th>木曜週数 (掲載 / 休載)</th>
              <th>月間総言及数 (件)</th>
              <th>月間Xポスト数 (件)</th>
              <th>月間書評・レビュー数 (件)</th>
              <th>週平均言及数 (件/週)</th>
              <th>月間最大週間言及数</th>
              <th>累計言及数 (件)</th>
              <th>主要トピック・新刊・イベント</th>
            </tr>
          </thead>
          <tbody id="monthly-mentions-tbody"></tbody>
        </table>
      </div>

      <!-- Filterable 183-Week Master Table -->
      <div class="toolbar">
        <div class="filter-group">
          <input type="text" id="wk-search" class="input-search" placeholder="週次検索（例：休載、桜田門、寺田屋、さがドーン、龍馬、勝海舟、2026-12）..." oninput="renderWeeklyHeatTable()" />
          <select id="wk-status" class="select-filter" onchange="renderWeeklyHeatTable()">
            <option value="ALL">すべての掲載・休載ステータス（全183週）</option>
            <option value="🟢 本編掲載">🟢 本編掲載週のみ（131週）</option>
            <option value="🟣 番外編掲載">🟣 番外編掲載週（1週）</option>
            <option value="🟠 本編休載">🟠 本編休載・『さがドーン』集中連載（5週）</option>
            <option value="🟡 休載">🟡 計画休載・単行本連動・休載イラスト週（32週）</option>
            <option value="⚪ 雑誌合併号休刊">⚪ 雑誌合併号休刊週（14週）</option>
            <option value="HIATUS_ALL">⚠️ すべての本編休載・休刊・スピンオフ週（51週）</option>
          </select>
          <select id="wk-arc" class="select-filter" onchange="renderWeeklyHeatTable()">
            <option value="ALL">すべての時期・シリーズ章（全15フェーズ）</option>
            <option value="ARC-01">ARC-01: 第1巻・薩摩抜擢＆江戸お庭方編</option>
            <option value="ARC-02">ARC-02: 第2巻・将軍継嗣問題＆島津斉彬急逝編</option>
            <option value="ARC-03">ARC-03: 第3巻・安政の大獄＆西郷入水編</option>
            <option value="ARC-04">ARC-04: 第4巻・桜田門外の変＆大久保覚醒編</option>
            <option value="ARC-05">ARC-05: 第5巻・九州横断バディ＆番外長州編</option>
            <option value="ARC-06">ARC-06: 第6巻・久光率兵上京＆大坂離間工作編</option>
            <option value="ARC-07">ARC-07: 第7巻・寺田屋事件（敵は寺田屋になし）編</option>
            <option value="ARC-08">ARC-08: 第8巻・生麦事件＆川路と澤の祝言編</option>
            <option value="ARC-09">ARC-09: 第9巻・多賀者終焉＆長州「奇傑の狂想曲」編</option>
            <option value="ARC-10">ARC-10: 第10巻・薩英戦争（錦江湾砲撃戦）編</option>
            <option value="ARC-11">ARC-11: 第11巻・朔平門外の変＆八月十八日の政変編</option>
            <option value="ARC-12">ARC-12: 第12巻・参与会議（慶喜vs小松）＆池田屋事件編</option>
            <option value="SP-01">SP-01: 公式スピンオフ『さがドーン』短期集中連載期</option>
            <option value="ARC-13">ARC-13: 第13巻・禁門の変（蛤御門の変）編</option>
            <option value="ARC-14">ARC-14: 第14巻収録予定・第一次長州征討＆坂本龍馬編</option>
          </select>
          <button class="btn-action" onclick="resetWeeklyFilters()">フィルタ解除</button>
        </div>
        <div class="export-group">
          <span id="wk-count-label" style="font-size:12px;color:var(--accent-gold);font-weight:700;"></span>
          <button class="btn-action primary" onclick="exportTableData('weekly_heat', 'tsv_copy')">📋 週次データ(183週)をTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('weekly_heat', 'csv_download')">⬇ 週次CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>週ID / 発売日(木)</th>
              <th>モーニング号数</th>
              <th>掲載・休載ステータス</th>
              <th>話数 / 休載種別</th>
              <th>時期・シリーズ章</th>
              <th>週次言及数 (件) ｜ 総合熱量</th>
              <th>主要イベント・単行本・バズ契機</th>
              <th>掲載サブタイトル ／ 休載理由・休載効果・熱量分析メモ</th>
            </tr>
          </thead>
          <tbody id="weekly-heat-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 1: READER PERSONAS & CONVERSION FUNNEL DASHBOARD                  -->
    <!-- ===================================================================== -->
    <section id="tab-readers" class="tab-section">
      <div class="heat-kpi-grid">
        <div class="stat-card">
          <div class="stat-label">👥 歴史ファン・大河・研究者層（最大勢力）</div>
          <div class="stat-value" style="color:var(--accent-gold);">30.0%</div>
          <div class="stat-sub">久光・直弼・慶喜再定義＆インテリジェンス戦を絶賛</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">⚡ モーニング本誌・DAYSリアタイ実況層</div>
          <div class="stat-value" style="color:#38bdf8;">25.0%</div>
          <div class="stat-sub">木曜0時のシリアスドーン＆休載明け反動スパイク牽引</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">👮 『ハコヅメ』作家買い・刑事警察ファン層</div>
          <div class="stat-value" style="color:#6ee7b7;">22.0%</div>
          <div class="stat-sub">「川路が源係長に激似」ブラックユーモア＆実務リアリズム</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">🌋 鹿児島・佐賀・地域聖地巡礼層</div>
          <div class="stat-value" style="color:#f97316;">8.0%</div>
          <div class="stat-sub">ガチ薩摩弁・仙巌園展・佐賀駅書店で3時間完売の熱狂</div>
        </div>
      </div>

      <!-- Funnel Progress Overview -->
      <div class="heat-chart-box" style="margin-bottom:20px;">
        <h3 style="color:#fff;font-size:15px;margin-bottom:12px;">🔄 読者の巻別・心理変容プロセス（なぜ3〜4巻で生涯ベスト漫画に化けるのか？）</h3>
        <div class="grid grid-cols-1 md:grid-cols-5 gap-3" id="funnel-cards-container"></div>
      </div>

      <!-- 7 Personas Master Table -->
      <div class="toolbar">
        <div class="filter-group">
          <strong style="color:var(--accent-gold);">📊 7大読者ペルソナ詳細（流入フック・熱狂要因・離脱の壁・対策）</strong>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('personas', 'tsv_copy')">📋 ペルソナ表をTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('personas', 'csv_download')">⬇ ペルソナCSVダウンロード</button>
          <button class="btn-action primary" onclick="exportTableData('funnel', 'tsv_copy')">📋 ファンネル表をTSVコピー</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>セグメントID</th>
              <th>読者セグメント名</th>
              <th>シェア</th>
              <th>主な生息媒体</th>
              <th>読者層デモグラフィック</th>
              <th>作品への流入フック</th>
              <th>最大の熱狂ポイント（何が刺さっているか）</th>
              <th>躊躇・離脱の壁（何が引っかかるか）</th>
              <th>読者定着・ファン化の要因</th>
              <th>今後の推奨アプローチ</th>
            </tr>
          </thead>
          <tbody id="personas-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 2: GRANULAR MENTIONS & SNS/REVIEW DATABASE (BY SITE / ATTRIBUTE)  -->
    <!-- ===================================================================== -->
    <section id="tab-mentions" class="tab-section">
      <!-- Quick 0-Token Classifier & Adder -->
      <div class="quick-add-box">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
          <strong style="color:#6ee7b7;font-size:13.5px;">⚡ クイック0トークン解析＆レコード追加（Xのポストやレビュー本文を貼るだけで属性・感情・根拠タグを自動判定）</strong>
          <span style="font-size:11.5px;color:#94a3b8;">※大量データは <code>inbox/</code> フォルダに入れて <code>./update_all.sh</code> を実行</span>
        </div>
        <div class="quick-add-grid">
          <input type="text" id="qa-date" class="input-search" placeholder="投稿日 (例: 2026-10-16)" style="min-width:120px;" />
          <input type="text" id="qa-handle" class="input-search" placeholder="投稿者・@アカウント名" style="min-width:150px;" />
          <input type="text" id="qa-url" class="input-search" placeholder="言及元URL (https://x.com/... や bookmeter等)" style="min-width:220px;" />
          <input type="text" id="qa-scope" class="input-search" placeholder="対象巻・話 (例: 第12巻 / 第125話)" style="min-width:140px;" />
        </div>
        <div style="display:flex;gap:8px;margin-top:8px;">
          <input type="text" id="qa-text" class="input-search" style="flex:1;" placeholder="ここにXのポスト本文やレビュー本文を貼り付けてください..." />
          <button class="btn-action primary" onclick="quickAnalyzeAndAdd()">＋ 0トークン自動判定して表に追加</button>
        </div>
      </div>

      <div class="toolbar">
        <div class="filter-group">
          <input type="text" id="men-search" class="input-search" placeholder="本文・投稿者・ID・キーワード検索（例：八月十八日、下ネタ、多賀者、@mindcircus333）..." oninput="renderMentions()" />
          <select id="men-site" class="select-filter" onchange="renderMentions()">
            <option value="ALL">すべての媒体・サイト（厳密分別）</option>
            <option value="X (旧Twitter)">🐦 X (旧Twitter) / Togetter</option>
            <option value="読書メーター">📗 読書メーター</option>
            <option value="Amazon.co.jp">📦 Amazon.co.jp</option>
            <option value="ブクログ">📘 ブクログ (Booklog)</option>
            <option value="コミックシーモア">📙 コミックシーモア</option>
            <option value="楽天ブックス">📕 楽天ブックス</option>
            <option value="まんが王国">👑 まんが王国</option>
            <option value="めちゃコミック">📱 めちゃコミック</option>
            <option value="ブックライブ">📚 ブックライブ</option>
            <option value="マガポケ">💬 マガポケ / コミックDAYSコメント</option>
            <option value="note">📝 note</option>
            <option value="はてなブログ">✒️ はてなブログ</option>
            <option value="Amebaブログ">🍀 Amebaブログ</option>
            <option value="個人書評">🔍 個人書評・検証サイト</option>
            <option value="商業メディア">📰 商業メディア・新聞・書店証言</option>
          </select>
          <select id="men-attr" class="select-filter" onchange="renderMentions()">
            <option value="ALL">すべてのアカウント属性</option>
            <option value="①公式・作者・関係者">①公式・作者・関係者</option>
            <option value="②歴史ファン・研究者層">②歴史ファン・研究者層</option>
            <option value="③『ハコヅメ』ファン層">③『ハコヅメ』ファン層</option>
            <option value="④地元・聖地層">④地元・聖地層（鹿児島・佐賀）</option>
            <option value="⑤書店員・メディア・レビュアー層">⑤書店員・メディア・レビュアー層</option>
            <option value="⑥一般読者・リアタイ層">⑥一般読者・リアタイ層</option>
            <option value="⑦BL・バディ好き女性読者層">⑦BL・バディ好き女性読者層</option>
          </select>
          <select id="men-sentiment" class="select-filter" onchange="renderMentions()">
            <option value="ALL">すべての感情極性（ポジネガ）</option>
            <option value="ポジティブ（熱狂・絶賛）">🔥 ポジティブ（熱狂・絶賛）</option>
            <option value="ポジティブ（感涙・エモい）">😭 ポジティブ（感涙・エモい）</option>
            <option value="ポジティブ（考察・納得）">🧠 ポジティブ（考察・納得）</option>
            <option value="ポジティブ＋課題指摘（両面）">⚖️ ポジティブ＋課題指摘（両面）</option>
            <option value="ネガティブ・離脱要因（課題・不満）">⚠️ ネガティブ・離脱要因（課題・不満）</option>
            <option value="改善要望（アニメ化・演出等）">📢 改善要望（アニメ化・演出等）</option>
          </select>
          <select id="men-factor" class="select-filter" onchange="renderMentions()">
            <option value="ALL">すべての根拠タグ（人気POP / 課題IMP）</option>
            <option value="POP-01">POP-01: 西南戦争へのカウントダウン構造</option>
            <option value="POP-02">POP-02: 幕末政局の「超現代訳」と情報戦</option>
            <option value="POP-03">POP-03: キャラ造形とバディ感</option>
            <option value="POP-04">POP-04: 笑いと惨劇の激しい緩急</option>
            <option value="POP-05">POP-05: 元警察官視点と史料考証の信頼</option>
            <option value="POP-06">POP-06: ガチ薩摩弁と自治体・声優コラボ</option>
            <option value="POP-07">POP-07: 久光・井伊・慶喜らの多面的再定義</option>
            <option value="IMP-01">IMP-01: [課題] 下ネタの多さとギャグ挿入タイミング</option>
            <option value="IMP-02">IMP-02: [課題] タイトル混同(ダンダダン)と主人公知名度</option>
            <option value="IMP-03">IMP-03: [課題] 多賀者等の創作設定・薩摩びいきへの違和感</option>
            <option value="IMP-04">IMP-04: [課題] 人物・派閥増加による中盤以降の複雑化・テンポ</option>
            <option value="IMP-05">IMP-05: [要望] アニメ化・ボイス化の早期実現希望</option>
            <option value="IMP-06">IMP-06: [課題] 暴力・粛清描写の重さと心理的しんどさ</option>
          </select>
          <button class="btn-action" onclick="resetMentionFilters()">フィルタ解除</button>
        </div>
        <div class="export-group">
          <span id="men-count-label" style="font-size:12px;color:var(--accent-gold);font-weight:700;"></span>
          <button class="btn-action primary" onclick="exportCurrentMentions('tsv_copy')">📋 絞り込み結果をTSVコピー</button>
          <button class="btn-action gold" onclick="exportCurrentMentions('csv_download')">⬇ CSVダウンロード</button>
        </div>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID / 投稿日</th>
              <th>媒体・サイト名（厳密分別）</th>
              <th>投稿者 / アカウント属性</th>
              <th>対象巻・話 / 評価</th>
              <th>感情極性（ポジネガ）</th>
              <th>人気の根拠 / 改善点の根拠タグ</th>
              <th>具体的な言及内容（引用・要約）＆ エビデンス分析</th>
              <th>言及元URL</th>
            </tr>
          </thead>
          <tbody id="mentions-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 2: EVIDENCE MATRIX (POPULARITY & IMPROVEMENT FACTORS)             -->
    <!-- ===================================================================== -->
    <section id="tab-evidence" class="tab-section">
      <div class="toolbar">
        <div class="filter-group">
          <span style="font-size:13px;color:#cbd5e1;">
            💡 <strong>「なぜ人気なのか（POP-01〜07）」「どこが改善点・課題なのか（IMP-01〜06）」</strong>を、言及元レコードと紐づけて根拠づけるマトリクスです。「🔍 根拠レコードを表示」を押すとタブ1で該当する全投稿・レビューを即座に一覧表示します。
          </span>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('evidence', 'tsv_copy')">📋 マトリクスをTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('evidence', 'csv_download')">⬇ CSVダウンロード</button>
        </div>
      </div>

      <div class="table-wrap" style="margin-bottom:24px;">
        <table>
          <thead>
            <tr>
              <th>要因ID</th>
              <th>種別</th>
              <th>要因・論点タイトル</th>
              <th>根拠件数</th>
              <th>言及が確認された媒体・サイト内訳</th>
              <th>具体的な分析内容・背景</th>
              <th>今後の活用・改善アクション示唆</th>
              <th>逆引き検証</th>
            </tr>
          </thead>
          <tbody id="evidence-tbody"></tbody>
        </table>
      </div>

      <h2 style="font-size:17px;margin-bottom:10px;color:var(--accent-gold);">📊 主要7大レビュープラットフォーム 評価スコア・母集団比較</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>プラットフォーム</th>
              <th>評価スコア</th>
              <th>レビュー規模</th>
              <th>主な読者層</th>
              <th>レビュー傾向・特徴的な声</th>
              <th>URL</th>
            </tr>
          </thead>
          <tbody id="platform-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 3: CHARACTERS × HISTORICAL COMPARISON                             -->
    <!-- ===================================================================== -->
    <section id="tab-characters" class="tab-section">
      <div class="toolbar">
        <div class="filter-group">
          <input type="text" id="char-search" class="input-search" placeholder="人物名・特徴・史実で検索（例：川路、西郷、大久保、久光、慶喜、半次郎）..." oninput="renderCharacters()" />
          <select id="char-faction" class="select-filter" onchange="renderCharacters()">
            <option value="ALL">すべての陣営・藩</option>
            <option value="薩摩藩">薩摩藩</option>
            <option value="幕府">幕府・一橋家・彦根藩</option>
            <option value="朝廷">朝廷・公家</option>
            <option value="長州藩">長州藩</option>
            <option value="土佐藩">土佐藩・幕臣</option>
            <option value="新選組">新選組・会津藩</option>
            <option value="佐賀藩">佐賀藩（スピンオフ『さがドーン』）</option>
          </select>
          <select id="char-view-mode" class="select-filter" onchange="renderCharacters()">
            <option value="cards">詳細カード表示</option>
            <option value="table">スプレッドシート表形式</option>
          </select>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportCurrentCharacters('tsv_copy')">📋 TSVコピー</button>
          <button class="btn-action gold" onclick="exportCurrentCharacters('csv_download')">⬇ CSVダウンロード</button>
        </div>
      </div>
      <div id="char-container"></div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 4: HISTORICAL EVENTS × DANDAWN INTERPRETATION                     -->
    <!-- ===================================================================== -->
    <section id="tab-history" class="tab-section">
      <div class="toolbar">
        <div class="filter-group">
          <input type="text" id="hist-search" class="input-search" placeholder="歴史イベント・人物名で検索..." oninput="renderHistoryEvents()" />
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('history', 'tsv_copy')">📋 TSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('history', 'csv_download')">⬇ CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>歴史イベント名</th>
              <th>発生年</th>
              <th>収録巻</th>
              <th>一般的な歴史通説・教科書の記述</th>
              <th>『だんドーン』での描かれ方・泰三子史観の独自解釈</th>
              <th>主要関連キャラクター</th>
            </tr>
          </thead>
          <tbody id="history-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 5: VOLUMES & ALL 125 EPISODES                                     -->
    <!-- ===================================================================== -->
    <section id="tab-volumes" class="tab-section">
      <div class="toolbar">
        <div class="filter-group">
          <strong>📚 単行本（既刊12巻＋未収録分＋公式スピンオフ『さがドーン』）一覧</strong>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('volumes', 'tsv_copy')">📋 単行本一覧をTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('volumes', 'csv_download')">⬇ 単行本CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap" style="margin-bottom:24px;">
        <table>
          <thead>
            <tr>
              <th>巻数</th>
              <th>発売日 / ISBN</th>
              <th>表紙キャラ</th>
              <th>収録話</th>
              <th>描かれている歴史イベント</th>
              <th>あらすじ</th>
              <th>読者の反響・評価ポイント</th>
            </tr>
          </thead>
          <tbody id="volumes-tbody"></tbody>
        </table>
      </div>

      <div class="toolbar">
        <div class="filter-group">
          <input type="text" id="ep-search" class="input-search" placeholder="全131話サブタイトル・歴史イベント検索..." oninput="renderEpisodes()" />
          <select id="ep-vol-filter" class="select-filter" onchange="renderEpisodes()">
            <option value="ALL">すべての収録巻（第1話〜第131話最新）</option>
            <option value="第1巻">第1巻</option>
            <option value="第2巻">第2巻</option>
            <option value="第3巻">第3巻</option>
            <option value="第4巻">第4巻</option>
            <option value="第5巻">第5巻</option>
            <option value="第6巻">第6巻</option>
            <option value="第7巻">第7巻</option>
            <option value="第8巻">第8巻</option>
            <option value="第9巻">第9巻</option>
            <option value="第10巻">第10巻</option>
            <option value="第11巻">第11巻</option>
            <option value="第12巻">第12巻</option>
            <option value="第13巻">第13巻（2026年12月22日発売確定）</option>
            <option value="未収録">単行本未収録（第115話〜第131話最新『禁門の変終幕・龍馬・勝海舟・極秘命令』）</option>
          </select>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('episodes', 'tsv_copy')">📋 全話リストをTSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('episodes', 'csv_download')">⬇ 全話CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>通し番号</th>
              <th>話数</th>
              <th>サブタイトル</th>
              <th>収録巻</th>
              <th>描かれている歴史イベント・内容</th>
            </tr>
          </thead>
          <tbody id="episodes-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- ===================================================================== -->
    <!-- TAB 6: INTERVIEWS, COLLABS & ZERO-TOKEN AUTO-UPDATE SYSTEM GUIDE      -->
    <!-- ===================================================================== -->
    <section id="tab-media" class="tab-section">
      <div class="quick-add-box" style="border-color:var(--accent-blue);margin-bottom:20px;">
        <h3 style="color:var(--accent-blue);margin-bottom:8px;">🔄 いつでも最新情報に更新できる「0トークン自動収集・更新パイプライン」の使い方</h3>
        <p style="font-size:13px;color:#cbd5e1;margin-bottom:8px;">
          LLMのトークンを消費せずに、いつでも最新記事・レビュー・X（旧Twitter）の言及を収集・属性判定・ポジネガ解析して全CSV/TSV/SQLite/Web画面を更新できます：
        </p>
        <pre style="background:#0b0f17;padding:12px;border-radius:8px;color:#6ee7b7;font-size:12.5px;overflow-x:auto;"># 1. ワンコマンドでWeb新着（note API・ニュースRSS）＋ inbox/ 内のX検索データを0トークン収集・DB＆CSV全更新
./update_all.sh

# 2. もし大量の新規データをAIに要約させたい場合（トークン消費を約88%削減した超圧縮バッチファイルを生成）
python3 scripts/update_pipeline.py --fetch-web --export-llm-compact</pre>
      </div>

      <div class="toolbar">
        <div class="filter-group">
          <strong>🎤 泰三子先生インタビュー・制作秘話・公式コラボ企画一覧</strong>
        </div>
        <div class="export-group">
          <button class="btn-action primary" onclick="exportTableData('media', 'tsv_copy')">📋 TSVコピー</button>
          <button class="btn-action gold" onclick="exportTableData('media', 'csv_download')">⬇ CSVダウンロード</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>種別</th>
              <th>公開・開催日</th>
              <th>タイトル・企画名</th>
              <th>登壇者・関係者</th>
              <th>内容詳細・要約</th>
              <th>関連URL</th>
            </tr>
          </thead>
          <tbody id="media-tbody"></tbody>
        </table>
      </div>
    </section>
  </main>

  <div id="toast">コピーしました！</div>

  <script>
    const DB = __DB_JSON_PLACEHOLDER__;

    document.getElementById('stat-total-mentions').textContent = `${DB.mentions_and_reviews.length}件（全件URL・出典付）`;
    document.getElementById('stat-last-updated').textContent = DB.metadata.last_updated || '-';

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.style.display = 'block';
      setTimeout(() => { t.style.display = 'none'; }, 2800);
    }

    function switchTab(tabId, btnEl) {
      document.querySelectorAll('.tab-section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.getElementById(tabId).classList.add('active');
      if (btnEl) btnEl.classList.add('active');
    }

    function escapeHtml(str) {
      if (str === null || str === undefined) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }

    // -------------------------------------------------------------------------
    // TAB 1: MENTIONS & REVIEWS (SITE / ATTRIBUTE / SENTIMENT / EVIDENCE)
    // -------------------------------------------------------------------------
    function getFilteredMentions() {
      const q = (document.getElementById('men-search').value || '').trim().toLowerCase();
      const site = document.getElementById('men-site').value;
      const attr = document.getElementById('men-attr').value;
      const sent = document.getElementById('men-sentiment').value;
      const factor = document.getElementById('men-factor').value;

      return DB.mentions_and_reviews.filter(m => {
        if (site !== 'ALL' && !m.site_name.includes(site) && !m.media_category.includes(site)) return false;
        if (attr !== 'ALL' && !m.account_attribute.includes(attr)) return false;
        if (sent !== 'ALL' && m.sentiment !== sent) return false;
        if (factor !== 'ALL' && !m.popularity_factor_tag.includes(factor) && !m.improvement_factor_tag.includes(factor)) return false;
        if (!q) return true;
        const hay = [
          m.id, m.posted_date, m.media_category, m.site_name, m.author_handle,
          m.account_attribute, m.target_scope, m.sentiment,
          m.popularity_factor_tag, m.improvement_factor_tag,
          m.content_quote_or_summary, m.evidence_analysis, m.source_url
        ].join(' ').toLowerCase();
        return hay.includes(q);
      });
    }

    function sentimentBadgeClass(s) {
      if (!s) return 'blue';
      if (s.includes('ネガティブ')) return '';
      if (s.includes('両面') || s.includes('要望')) return 'gold';
      if (s.includes('感涙')) return 'purple';
      if (s.includes('考察')) return 'blue';
      return 'emerald';
    }

    function renderMentions() {
      const list = getFilteredMentions();
      document.getElementById('men-count-label').textContent = `表示中: ${list.length} / ${DB.mentions_and_reviews.length} 件`;
      const tbody = document.getElementById('mentions-tbody');
      tbody.innerHTML = list.map(m => `
        <tr>
          <td style="white-space:nowrap;">
            <strong>${escapeHtml(m.id)}</strong><br>
            <span style="font-size:11px;color:#94a3b8;">📅 ${escapeHtml(m.posted_date)}</span>
          </td>
          <td>
            <span class="badge blue">${escapeHtml(m.site_name)}</span><br>
            <span style="font-size:11px;color:#94a3b8;">${escapeHtml(m.media_category)}</span>
          </td>
          <td>
            <strong>${escapeHtml(m.author_handle)}</strong><br>
            <span class="badge purple" style="margin-top:3px;">${escapeHtml(m.account_attribute)}</span>
          </td>
          <td>
            <strong>${escapeHtml(m.target_scope)}</strong><br>
            <span style="font-size:11.5px;color:var(--accent-gold);">${escapeHtml(m.rating_display)}</span>
          </td>
          <td>
            <span class="badge ${sentimentBadgeClass(m.sentiment)}">${escapeHtml(m.sentiment)}</span>
          </td>
          <td style="font-size:11.5px;">
            ${m.popularity_factor_tag !== 'なし' ? `<div style="color:#6ee7b7;margin-bottom:4px;">✅ ${escapeHtml(m.popularity_factor_tag)}</div>` : ''}
            ${m.improvement_factor_tag !== 'なし' ? `<div style="color:#fda4af;">⚠️ ${escapeHtml(m.improvement_factor_tag)}</div>` : ''}
          </td>
          <td>
            <div style="margin-bottom:6px;">${escapeHtml(m.content_quote_or_summary)}</div>
            <div style="font-size:11.5px;color:#94a3b8;background:rgba(0,0,0,0.25);padding:5px 8px;border-radius:4px;">
              💡 <strong>根拠・示唆：</strong>${escapeHtml(m.evidence_analysis)}
            </div>
          </td>
          <td style="white-space:nowrap;">
            <a href="${escapeHtml(m.source_url)}" target="_blank" rel="noopener">出典URL ↗</a>
          </td>
        </tr>
      `).join('');
    }

    function resetMentionFilters() {
      document.getElementById('men-search').value = '';
      document.getElementById('men-site').value = 'ALL';
      document.getElementById('men-attr').value = 'ALL';
      document.getElementById('men-sentiment').value = 'ALL';
      document.getElementById('men-factor').value = 'ALL';
      renderMentions();
    }

    function filterByFactorId(factorId) {
      resetMentionFilters();
      document.getElementById('men-factor').value = factorId;
      renderMentions();
      const firstBtn = document.querySelectorAll('.tab-btn')[0];
      switchTab('tab-mentions', firstBtn);
      showToast(`🔍 根拠タグ「${factorId}」に該当する言及レコードを絞り込みました`);
    }

    // Quick 0-Token In-Browser Classifier
    function quickAnalyzeAndAdd() {
      const text = (document.getElementById('qa-text').value || '').trim();
      if (!text) {
        showToast('⚠️ ポスト本文またはレビュー本文を入力してください');
        return;
      }
      const dateVal = (document.getElementById('qa-date').value || new Date().toISOString().slice(0, 10)).trim();
      const handleVal = (document.getElementById('qa-handle').value || '新規追加ユーザー').trim();
      const urlVal = (document.getElementById('qa-url').value || 'https://x.com/').trim();
      const scopeVal = (document.getElementById('qa-scope').value || '最新追加分').trim();

      // Detect site
      let cat = '個人書評サイト', site = 'Webレビュー';
      const u = urlVal.toLowerCase();
      if (u.includes('x.com') || u.includes('twitter.com') || handleVal.startsWith('@')) {
        cat = 'SNS (X / 旧Twitter)'; site = 'X (旧Twitter)';
      } else if (u.includes('bookmeter.com')) {
        cat = '読書メーター'; site = '読書メーター';
      } else if (u.includes('amazon.co.jp')) {
        cat = 'Amazon.co.jp'; site = 'Amazon.co.jp カスタマーレビュー';
      } else if (u.includes('booklog.jp')) {
        cat = 'ブクログ'; site = 'ブクログ (Booklog)';
      } else if (u.includes('cmoa.jp')) {
        cat = 'コミックシーモア'; site = 'コミックシーモア';
      } else if (u.includes('note.com')) {
        cat = 'note'; site = 'note';
      } else if (u.includes('hatena')) {
        cat = 'はてなブログ'; site = 'はてなブログ';
      }

      // Detect attribute
      let attr = '⑥一般読者・リアタイ層';
      const comb = (handleVal + ' ' + text).toLowerCase();
      if (comb.includes('公式') || comb.includes('@koban_joshi')) attr = '①公式・作者・関係者';
      else if (comb.includes('仙巌園') || comb.includes('鹿児島') || comb.includes('佐賀')) attr = '④地元・聖地層（鹿児島・佐賀）';
      else if (comb.includes('ハコヅメ') || comb.includes('藤部長') || comb.includes('源')) attr = '③『ハコヅメ』ファン層';
      else if (comb.includes('史実') || comb.includes('幕末') || comb.includes('大河') || comb.includes('薩摩藩') || comb.includes('慶喜')) attr = '②歴史ファン・研究者層';

      // Detect factors & sentiment
      let imp = 'なし';
      if (text.includes('下ネタ') || text.includes('春画') || text.includes('タイミング')) imp = 'IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）';
      else if (text.includes('ダンダダン') || text.includes('誰？')) imp = 'IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足';
      else if (text.includes('多賀者') || text.includes('創作') || text.includes('薩摩びいき')) imp = 'IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感';
      else if (text.includes('テンポ') || text.includes('難しい') || text.includes('ややこしく')) imp = 'IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下';
      else if (text.includes('アニメ化') || text.includes('映像化') || text.includes('声優')) imp = 'IMP-05: アニメ化・ボイスコミック化の早期実現要望（薩摩弁字幕必須）';
      else if (text.includes('しんどい') || text.includes('暴力') || text.includes('きつい')) imp = 'IMP-06: 暴力・粛清描写の重さと心理的しんどさ';

      let pop = 'POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点';
      if (text.includes('西南戦争') || text.includes('プロローグ') || text.includes('激重')) pop = 'POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造';
      else if (text.includes('目の光') || text.includes('緩急') || text.includes('泣いた') || text.includes('涙')) pop = 'POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）';
      else if (text.includes('薩摩弁') || text.includes('仙巌園') || text.includes('さがドーン')) pop = 'POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力';
      else if (text.includes('久光') || text.includes('井伊') || text.includes('慶喜') || text.includes('寺田屋')) pop = 'POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義';
      else if (text.includes('ハコヅメ') || text.includes('警察') || text.includes('警護')) pop = 'POP-05: 作者・泰三子への信頼と元警察官ならではの視点';

      let sent = 'ポジティブ（熱狂・絶賛）';
      if (imp.startsWith('IMP-05')) sent = '改善要望（アニメ化・演出等）';
      else if (text.includes('微妙') || text.includes('合わない') || text.includes('つまらない')) {
        sent = 'ネガティブ・離脱要因（課題・不満）';
      } else if (imp !== 'なし') {
        sent = 'ポジティブ＋課題指摘（両面）';
      } else if (text.includes('涙') || text.includes('泣')) {
        sent = 'ポジティブ（感涙・エモい）';
      }

      const newId = `CUSTOM-${String(DB.mentions_and_reviews.length + 1).padStart(3, '0')}`;
      DB.mentions_and_reviews.unshift({
        id: newId,
        posted_date: dateVal,
        media_category: cat,
        site_name: site,
        author_handle: handleVal,
        account_attribute: attr,
        target_scope: scopeVal,
        rating_display: 'クイック追加',
        sentiment: sent,
        popularity_factor_tag: pop,
        improvement_factor_tag: imp,
        content_quote_or_summary: text,
        evidence_analysis: 'ブラウザ内0トークン自動分類エンジンにより即時判定・追加されたレコード。',
        source_url: urlVal
      });

      document.getElementById('qa-text').value = '';
      document.getElementById('stat-total-mentions').textContent = `${DB.mentions_and_reviews.length}件（全件URL・出典付）`;
      renderMentions();
      showToast(`✅ ${newId} を0トークン自動分類して先頭に追加しました！そのままTSVコピーやCSV出力が可能です。`);
    }

    // -------------------------------------------------------------------------
    // TAB 2: EVIDENCE MATRIX & PLATFORMS
    // -------------------------------------------------------------------------
    function renderEvidenceMatrix() {
      const tbody = document.getElementById('evidence-tbody');
      tbody.innerHTML = DB.evidence_matrix.map(ev => {
        const isPop = ev.factor_type.includes('人気');
        return `
          <tr>
            <td><strong>${escapeHtml(ev.factor_id)}</strong></td>
            <td><span class="badge ${isPop ? 'emerald' : 'gold'}">${escapeHtml(ev.factor_type)}</span></td>
            <td><strong>${escapeHtml(ev.factor_name)}</strong><br><span style="font-size:11px;color:#94a3b8;">${escapeHtml(ev.category)}</span></td>
            <td style="font-size:16px;font-weight:800;color:var(--accent-gold);text-align:center;">${escapeHtml(ev.evidence_count)}件</td>
            <td style="font-size:11.5px;color:#bae6fd;">${escapeHtml(ev.supporting_media_breakdown)}<br><span style="color:#64748b;font-size:10.5px;">ID: ${escapeHtml(ev.supporting_record_ids)}</span></td>
            <td>${escapeHtml(ev.description)}</td>
            <td style="color:#fde68a;">${escapeHtml(ev.strategic_implication)}</td>
            <td style="white-space:nowrap;">
              <button class="btn-action primary" onclick="filterByFactorId('${escapeHtml(ev.factor_id)}')">🔍 根拠レコードを表示</button>
            </td>
          </tr>
        `;
      }).join('');

      document.getElementById('platform-tbody').innerHTML = DB.platform_ratings.map(p => `
        <tr>
          <td><strong>${escapeHtml(p.platform_name)}</strong></td>
          <td style="color:var(--accent-gold);font-weight:800;">${escapeHtml(p.rating_score)}</td>
          <td>${escapeHtml(p.review_volume)}</td>
          <td>${escapeHtml(p.main_audience)}</td>
          <td>${escapeHtml(p.summary_trend)}</td>
          <td><a href="${escapeHtml(p.source_url)}" target="_blank" rel="noopener">サイトURL ↗</a></td>
        </tr>
      `).join('');
    }

    // -------------------------------------------------------------------------
    // TAB 3: CHARACTERS
    // -------------------------------------------------------------------------
    function getFilteredCharacters() {
      const q = (document.getElementById('char-search').value || '').trim().toLowerCase();
      const faction = document.getElementById('char-faction').value;
      return DB.characters.filter(c => {
        if (faction !== 'ALL' && !c.faction.includes(faction)) return false;
        if (!q) return true;
        return [
          c.name, c.reading, c.faction, c.sub_group, c.hakozume_parallel,
          c.manga_portrayal, c.gag_traits, c.serious_traits,
          c.historical_facts, c.comparison_analysis, c.future_fate, c.key_episodes
        ].join(' ').toLowerCase().includes(q);
      });
    }

    function renderCharacters() {
      const list = getFilteredCharacters();
      const mode = document.getElementById('char-view-mode').value;
      const container = document.getElementById('char-container');
      if (mode === 'cards') {
        container.innerHTML = `<div class="cards-grid">` + list.map(c => `
          <div class="char-card">
            <div class="char-header">
              <div class="char-title-row">
                <div>
                  <div class="char-name">${escapeHtml(c.name)}</div>
                  <div class="char-reading">${escapeHtml(c.reading)} ｜ 初登場：${escapeHtml(c.first_appearance_vol)}</div>
                </div>
                <span class="badge">${escapeHtml(c.faction)}</span>
              </div>
              <div class="char-sub">${escapeHtml(c.sub_group)}</div>
              <div style="font-size:11.5px;color:#94a3b8;margin-top:3px;">💡 『ハコヅメ』対応：${escapeHtml(c.hakozume_parallel)}</div>
            </div>
            <div class="box-section">
              <span class="box-label">🎭 作中での人物像・特徴</span>
              ${escapeHtml(c.manga_portrayal)}
            </div>
            <div class="box-section gag">
              <span class="box-label">😂 ギャグ描写・愛嬌ポイント</span>
              ${escapeHtml(c.gag_traits)}
            </div>
            <div class="box-section serious">
              <span class="box-label">🔥 シリアス描写・名シーン</span>
              ${escapeHtml(c.serious_traits)}
            </div>
            <div class="box-section history">
              <span class="box-label">📜 史実との比較・泰三子独自の解釈・元ネタ</span>
              <strong>【史実】</strong>${escapeHtml(c.historical_facts)}<br><br>
              <strong>【比較考察】</strong>${escapeHtml(c.comparison_analysis)}
            </div>
            <div class="box-section fate">
              <span class="box-label">⚔️ 明治以降・西南戦争での運命 ／ 関連回</span>
              ${escapeHtml(c.future_fate)}<br>
              <span style="color:#94a3b8;font-size:11.5px;">📌 主要回：${escapeHtml(c.key_episodes)}</span>
            </div>
          </div>
        `).join('') + `</div>`;
      } else {
        container.innerHTML = `
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>人物名</th>
                  <th>陣営</th>
                  <th>ハコヅメ対応</th>
                  <th>作中での人物像（ギャグ／シリアス）</th>
                  <th>史実の経歴</th>
                  <th>史実比較・泰三子史観の独自解釈</th>
                  <th>明治・西南戦争での運命</th>
                </tr>
              </thead>
              <tbody>
                ${list.map(c => `
                  <tr>
                    <td>${escapeHtml(c.id)}</td>
                    <td><strong>${escapeHtml(c.name)}</strong><br><span style="font-size:11px;color:#94a3b8;">${escapeHtml(c.sub_group)}</span></td>
                    <td><span class="badge">${escapeHtml(c.faction)}</span></td>
                    <td>${escapeHtml(c.hakozume_parallel)}</td>
                    <td>${escapeHtml(c.manga_portrayal)}<br><br><strong>【ギャグ】</strong>${escapeHtml(c.gag_traits)}<br><strong>【シリアス】</strong>${escapeHtml(c.serious_traits)}</td>
                    <td>${escapeHtml(c.historical_facts)}</td>
                    <td>${escapeHtml(c.comparison_analysis)}</td>
                    <td>${escapeHtml(c.future_fate)}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          </div>
        `;
      }
    }

    // -------------------------------------------------------------------------
    // TAB 4, 5, 6: HISTORY, VOLUMES, EPISODES, MEDIA
    // -------------------------------------------------------------------------
    function renderHistoryEvents() {
      const q = (document.getElementById('hist-search').value || '').trim().toLowerCase();
      const list = DB.historical_events.filter(h => !q || [h.event_name, h.year, h.volumes, h.textbook_view, h.dandawn_interpretation, h.key_characters].join(' ').toLowerCase().includes(q));
      document.getElementById('history-tbody').innerHTML = list.map(h => `
        <tr>
          <td>${escapeHtml(h.event_id)}</td>
          <td><strong>${escapeHtml(h.event_name)}</strong></td>
          <td>${escapeHtml(h.year)}</td>
          <td><span class="badge">${escapeHtml(h.volumes)}</span></td>
          <td>${escapeHtml(h.textbook_view)}</td>
          <td style="color:#bae6fd;">${escapeHtml(h.dandawn_interpretation)}</td>
          <td>${escapeHtml(h.key_characters)}</td>
        </tr>
      `).join('');
    }

    function renderVolumes() {
      document.getElementById('volumes-tbody').innerHTML = DB.volumes.map(v => `
        <tr>
          <td><strong>${escapeHtml(v.volume_number)}</strong></td>
          <td>${escapeHtml(v.release_date)}<br><span style="font-size:11px;color:#94a3b8;">ISBN: ${escapeHtml(v.isbn)}</span></td>
          <td><span class="badge gold">${escapeHtml(v.cover_character)}</span></td>
          <td>${escapeHtml(v.episodes_range)}</td>
          <td><strong>${escapeHtml(v.historical_events)}</strong><br><span style="font-size:11px;color:#94a3b8;">${escapeHtml(v.historical_era)}</span></td>
          <td>${escapeHtml(v.synopsis)}</td>
          <td style="color:#fde68a;">${escapeHtml(v.reader_reception)}</td>
        </tr>
      `).join('');
    }

    function getFilteredEpisodes() {
      const q = (document.getElementById('ep-search').value || '').trim().toLowerCase();
      const vf = document.getElementById('ep-vol-filter').value;
      return DB.episodes.filter(e => {
        if (vf !== 'ALL' && !e.volume.includes(vf)) return false;
        if (!q) return true;
        return [e.episode_label, e.subtitle, e.volume, e.historical_context].join(' ').toLowerCase().includes(q);
      });
    }

    function renderEpisodes() {
      const list = getFilteredEpisodes();
      document.getElementById('episodes-tbody').innerHTML = list.map(e => `
        <tr>
          <td>${escapeHtml(e.ep_num)}</td>
          <td><strong>${escapeHtml(e.episode_label)}</strong></td>
          <td style="color:#fff;font-weight:700;">${escapeHtml(e.subtitle)}</td>
          <td><span class="badge blue">${escapeHtml(e.volume)}</span></td>
          <td>${escapeHtml(e.historical_context)}</td>
        </tr>
      `).join('');
    }

    function renderMedia() {
      document.getElementById('media-tbody').innerHTML = DB.media_and_interviews.map(m => `
        <tr>
          <td>${escapeHtml(m.media_id)}</td>
          <td><span class="badge gold">${escapeHtml(m.type)}</span></td>
          <td>${escapeHtml(m.date)}</td>
          <td><strong>${escapeHtml(m.title)}</strong></td>
          <td>${escapeHtml(m.participants)}</td>
          <td>${escapeHtml(m.summary)}</td>
          <td><a href="${escapeHtml(m.url)}" target="_blank" rel="noopener">URL ↗</a></td>
        </tr>
      `).join('');
    }

    // -------------------------------------------------------------------------
    // CSV / TSV EXPORT UTILITIES
    // -------------------------------------------------------------------------
    function rowsToDelimited(headers, rows, keys, delimiter) {
      const escapeCell = (val) => {
        const s = (val === null || val === undefined) ? '' : String(val).replace(/\\r?\\n/g, ' ');
        if (delimiter === ',') return '"' + s.replace(/"/g, '""') + '"';
        return s.replace(/\\t/g, ' ');
      };
      const lines = [headers.map(escapeCell).join(delimiter)];
      for (const r of rows) {
        lines.push(keys.map(k => escapeCell(r[k])).join(delimiter));
      }
      return lines.join('\\n');
    }

    function triggerDownloadOrCopy(filenameBase, headers, rows, keys, mode) {
      if (mode === 'tsv_copy') {
        const tsv = rowsToDelimited(headers, rows, keys, '\\t');
        navigator.clipboard.writeText(tsv).then(() => {
          showToast(`📋 ${rows.length}件をTSVコピーしました！スプレッドシートやExcelにそのまま貼り付け（Cmd+V）できます。`);
        });
      } else {
        const csv = '\\uFEFF' + rowsToDelimited(headers, rows, keys, ',');
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${filenameBase}.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        showToast(`⬇ ${filenameBase}.csv （${rows.length}件）をダウンロードしました！`);
      }
    }

    function exportCurrentMentions(mode) {
      const rows = getFilteredMentions();
      const headers = ["レコードID", "投稿・公開日", "媒体大分類", "サイト・媒体名（厳密分別）", "投稿者名・Xアカウント", "アカウント属性", "対象巻・話", "評価スコア・反響規模", "感情極性（ポジネガ分類）", "人気の根拠タグ", "改善点・課題の根拠タグ", "具体的な言及内容（引用・要約）", "エビデンス分析・示唆", "正確な出典URL"];
      const keys = ["id", "posted_date", "media_category", "site_name", "author_handle", "account_attribute", "target_scope", "rating_display", "sentiment", "popularity_factor_tag", "improvement_factor_tag", "content_quote_or_summary", "evidence_analysis", "source_url"];
      triggerDownloadOrCopy("dandawn_mentions_and_reviews_filtered", headers, rows, keys, mode);
    }

    function exportCurrentCharacters(mode) {
      const rows = getFilteredCharacters();
      const headers = ["ID", "人物名", "読み", "陣営・藩", "役職・立ち位置", "重要度", "初登場巻", "ハコヅメ対応タイプ", "作中での人物像・特徴", "ギャグ描写の特徴", "シリアス描写・名シーン", "史実の人物像・経歴", "史実との比較・泰三子独自の解釈・元ネタ", "明治以降・西南戦争での運命", "主要関連エピソード"];
      const keys = ["id", "name", "reading", "faction", "sub_group", "role_tier", "first_appearance_vol", "hakozume_parallel", "manga_portrayal", "gag_traits", "serious_traits", "historical_facts", "comparison_analysis", "future_fate", "key_episodes"];
      triggerDownloadOrCopy("dandawn_characters_comparison", headers, rows, keys, mode);
    }

    // -------------------------------------------------------------------------
    // TAB 0: WEEKLY & PERIOD HEAT TIMELINE + MENTION VOLUME VISUALIZATION
    // -------------------------------------------------------------------------
    let currentChartMode = 'mentions';

    function setChartMode(mode) {
      currentChartMode = mode;
      ['mentions', 'heat', 'monthly', 'cumulative'].forEach(m => {
        const btnId = 'btn-chart-' + (m === 'mentions' ? 'mentions' : (m === 'heat' ? 'heat' : (m === 'monthly' ? 'monthly' : 'cum')));
        const btn = document.getElementById(btnId);
        if (btn) {
          if (m === mode) {
            btn.classList.add('primary');
          } else {
            btn.classList.remove('primary');
          }
        }
      });
      renderHeatChart();
    }

    function getStatusColor(pubStatus) {
      if (!pubStatus) return '#10b981';
      if (pubStatus.startsWith('🟢')) return '#10b981';
      if (pubStatus.startsWith('🟣')) return '#a855f7';
      if (pubStatus.startsWith('🟠')) return '#f97316';
      if (pubStatus.startsWith('🟡')) return '#eab308';
      return '#64748b';
    }

    function getStatusBadgeClass(pubStatus) {
      if (!pubStatus) return 'emerald';
      if (pubStatus.startsWith('🟢')) return 'emerald';
      if (pubStatus.startsWith('🟣')) return 'purple';
      if (pubStatus.startsWith('🟠')) return '';
      if (pubStatus.startsWith('🟡')) return 'gold';
      return 'blue';
    }

    function selectWeekDetail(weekId) {
      const w = (DB.weekly_heat_timeline || []).find(r => r.week_id === weekId);
      if (!w) return;
      const box = document.getElementById('selected-week-box');
      const color = getStatusColor(w.pub_status);
      const mentionsFormatted = (w.total_mentions || 0).toLocaleString();
      const xFormatted = (w.estimated_x_mentions || 0).toLocaleString();
      const revFormatted = (w.estimated_review_mentions || 0).toLocaleString();
      const cumFormatted = (w.cumulative_mentions || 0).toLocaleString();

      box.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;">
          <div>
            <span class="badge" style="background:${color}33;border-color:${color};color:#fff;font-size:12px;">${escapeHtml(w.pub_status)}</span>
            <strong style="font-size:15px;color:#fff;margin-left:6px;">${escapeHtml(w.week_id)} ｜ 📅 ${escapeHtml(w.release_date)} （${escapeHtml(w.morning_issue)}）</strong>
            <span style="color:var(--accent-gold);font-weight:700;margin-left:10px;">${escapeHtml(w.episode_label)}</span>
          </div>
          <div style="text-align:right;">
            <div style="font-size:15px;font-weight:800;color:var(--accent-gold);">
              💬 推定週次言及数: <span style="font-size:17px;color:#fff;">${mentionsFormatted}</span> 件
            </div>
            <div style="font-size:11.5px;color:#94a3b8;margin-top:2px;">
              X(Twitter): <span style="color:#bae6fd;">${xFormatted}</span> 件 ｜ 書評・記事: <span style="color:#fde68a;">${revFormatted}</span> 件 ｜ 累計: <span style="color:#6ee7b7;">${cumFormatted}</span> 件
            </div>
          </div>
        </div>
        <div style="margin-top:8px;padding-top:8px;border-top:1px solid #1e293b;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
          <div style="color:#bae6fd;font-size:12.5px;">
            📌 <strong>時期・章：</strong>${escapeHtml(w.story_arc)}
            ${w.major_catalyst !== 'なし' ? ` ｜ 🎯 <strong>特大トピック：</strong><span style="color:#fde68a;font-weight:700;">${escapeHtml(w.major_catalyst)}</span>` : ''}
          </div>
          <div style="font-size:12.5px;font-weight:700;color:var(--accent-gold);">
            🔥 総合熱量: ${w.total_heat_score}pt <span style="font-size:11px;color:#94a3b8;font-weight:400;">(SNS: ${w.sns_x_heat}pt / メディア: ${w.review_media_heat}pt)</span>
          </div>
        </div>
        <div style="margin-top:6px;color:#e2e8f0;font-size:12.5px;line-height:1.5;">
          📝 <strong>詳細・休載理由／言及・熱量分析：</strong>${escapeHtml(w.heat_and_hiatus_analysis)}
        </div>
      `;
    }

    function filterWeeklyByArc(arcCode) {
      document.getElementById('wk-arc').value = arcCode;
      renderWeeklyHeatTable();
      showToast(`📊 時期「${arcCode}」の週次データに絞り込みました`);
    }

    function filterWeeklyByMonth(ym) {
      document.getElementById('wk-search').value = ym;
      renderWeeklyHeatTable();
      showToast(`📅 年月「${ym}」の週次データに絞り込みました`);
    }

    function resetWeeklyFilters() {
      document.getElementById('wk-search').value = '';
      document.getElementById('wk-status').value = 'ALL';
      document.getElementById('wk-arc').value = 'ALL';
      renderWeeklyHeatTable();
    }

    function getFilteredWeeklyHeat() {
      const list = DB.weekly_heat_timeline || [];
      const q = (document.getElementById('wk-search').value || '').trim().toLowerCase();
      const st = document.getElementById('wk-status').value;
      const arc = document.getElementById('wk-arc').value;

      return list.filter(w => {
        if (st === 'HIATUS_ALL') {
          if (w.pub_status.startsWith('🟢') || w.pub_status.startsWith('🟣')) return false;
        } else if (st !== 'ALL' && !w.pub_status.startsWith(st.slice(0, 2))) {
          return false;
        }
        if (arc !== 'ALL' && !w.story_arc.startsWith(arc)) return false;
        if (!q) return true;
        return [
          w.week_id, w.release_date, w.morning_issue, w.pub_status,
          w.episode_label, w.episode_or_hiatus_detail, w.story_arc,
          w.major_catalyst, w.heat_and_hiatus_analysis, w.matched_evidence_ids
        ].join(' ').toLowerCase().includes(q);
      });
    }

    function renderWeeklyHeatTable() {
      const all = DB.weekly_heat_timeline || [];
      const filtered = getFilteredWeeklyHeat();
      document.getElementById('wk-count-label').textContent = `表示中: ${filtered.length} / ${all.length} 週`;

      const tbody = document.getElementById('weekly-heat-tbody');
      tbody.innerHTML = filtered.map(w => {
        const badgeCls = getStatusBadgeClass(w.pub_status);
        const barColor = w.total_heat_score >= 90 ? '#e11d48' : (w.total_heat_score >= 75 ? '#f59e0b' : '#38bdf8');
        const mentions = (w.total_mentions || 0).toLocaleString();
        const mPct = Math.min(100, Math.max(8, Math.round(((w.total_mentions || 0) / 36000) * 100)));
        return `
          <tr onclick="selectWeekDetail('${escapeHtml(w.week_id)}')" style="cursor:pointer;">
            <td style="white-space:nowrap;">
              <strong>${escapeHtml(w.week_id)}</strong><br>
              <span style="font-size:11px;color:#94a3b8;">📅 ${escapeHtml(w.release_date)}</span>
            </td>
            <td style="white-space:nowrap;font-size:11.5px;color:#cbd5e1;">${escapeHtml(w.morning_issue)}</td>
            <td style="white-space:nowrap;"><span class="badge ${badgeCls}">${escapeHtml(w.pub_status)}</span></td>
            <td style="white-space:nowrap;"><strong>${escapeHtml(w.episode_label)}</strong></td>
            <td style="font-size:11.5px;color:#bae6fd;">${escapeHtml(w.story_arc)}</td>
            <td style="white-space:nowrap;">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
                <span style="font-weight:800;font-size:13.5px;color:#fff;">${mentions} 件</span>
                <span style="font-size:11px;color:var(--accent-gold);font-weight:700;">${w.total_heat_score}pt</span>
              </div>
              <div style="width:130px;height:6px;background:#1e293b;border-radius:3px;margin-top:4px;overflow:hidden;">
                <div style="width:${mPct}%;height:100%;background:${barColor};"></div>
              </div>
              <div style="font-size:10px;color:#94a3b8;margin-top:2px;">累計: ${(w.cumulative_mentions || 0).toLocaleString()}件</div>
            </td>
            <td style="font-size:11.5px;color:#fde68a;font-weight:700;">
              ${w.major_catalyst !== 'なし' ? escapeHtml(w.major_catalyst) : '<span style="color:#64748b;font-weight:400;">-</span>'}
            </td>
            <td style="font-size:12px;">
              <div>${escapeHtml(w.heat_and_hiatus_analysis)}</div>
              ${w.matched_evidence_ids !== 'なし' ? `<div style="font-size:10.5px;color:#6ee7b7;margin-top:3px;">🔗 紐づくDBエビデンス: ${escapeHtml(w.matched_evidence_ids)}</div>` : ''}
            </td>
          </tr>
        `;
      }).join('');
    }

    function renderHeatChart() {
      const weeks = DB.weekly_heat_timeline || [];
      const months = DB.monthly_mention_summary || [];
      const chartEl = document.getElementById('heat-bars-container');
      const titleEl = document.getElementById('chart-main-title');
      const subEl = document.getElementById('chart-sub-title');
      const axisEl = document.getElementById('chart-axis-labels');

      if (currentChartMode === 'mentions') {
        titleEl.textContent = '💬 週次言及数（件数ボリューム）推移チャート';
        subEl.textContent = '（バーの高さ＝週次推定言及件数 / 最大39,200件）';
        axisEl.innerHTML = `
          <span>2023.06 (連載開始 2.6万件)</span>
          <span>2024.01 (2巻・薩摩弁PV 3.5万件)</span>
          <span>2024.07 (4巻・桜田門 2.1万件)</span>
          <span>2025.02 (寺田屋事件 3.2万件)</span>
          <span>2025.11 (八月十八日 3.0万件)</span>
          <span>2026.05 (さがドーン 3.3万件)</span>
          <span>2026.08 (12巻同時発売 3.5万件)</span>
          <span>2026.10 (48号表紙・終幕 3.7万件)</span>
          <span>2026.11 (龍馬＆海舟 3.9万件)</span>
          <span>2026.12 (極秘命令 3.1万件)</span>
        `;
        chartEl.innerHTML = weeks.map(w => {
          const col = getStatusColor(w.pub_status);
          const hPct = Math.max(6, Math.round(((w.total_mentions || 0) / 40000) * 100));
          const isPeak = w.major_catalyst !== 'なし';
          return `
            <div class="heat-bar-col" onclick="selectWeekDetail('${escapeHtml(w.week_id)}')" title="${escapeHtml(w.release_date)} [${escapeHtml(w.pub_status)}] ${escapeHtml(w.episode_label)} : 言及数 ${(w.total_mentions || 0).toLocaleString()}件 (熱量 ${w.total_heat_score}pt)">
              ${isPeak ? `<div style="font-size:9px;margin-bottom:2px;">🔥</div>` : ''}
              <div class="heat-bar" style="height:${hPct}%;background:${col};"></div>
            </div>
          `;
        }).join('');
      } else if (currentChartMode === 'heat') {
        titleEl.textContent = '🔥 週次熱量スコア（0-100pt）推移チャート';
        subEl.textContent = '（バーの高さ＝熱量スコア / 100pt満点）';
        axisEl.innerHTML = `
          <span>2023.06 (連載開始 96pt)</span>
          <span>2024.01 (2巻・PV 97pt)</span>
          <span>2024.04 (3巻 93pt)</span>
          <span>2025.02 (寺田屋 98pt)</span>
          <span>2025.11 (八月十八日 99pt)</span>
          <span>2026.05 (さがドーン 97pt)</span>
          <span>2026.08 (12巻同時 99pt)</span>
          <span>2026.10 (終幕 97pt)</span>
          <span>2026.11 (龍馬登場 98pt)</span>
          <span>2026.12 (極秘命令 94pt)</span>
        `;
        chartEl.innerHTML = weeks.map(w => {
          const col = getStatusColor(w.pub_status);
          const hPct = Math.max(12, w.total_heat_score);
          const isPeak = w.major_catalyst !== 'なし';
          return `
            <div class="heat-bar-col" onclick="selectWeekDetail('${escapeHtml(w.week_id)}')" title="${escapeHtml(w.release_date)} [${escapeHtml(w.pub_status)}] ${escapeHtml(w.episode_label)} : 熱量 ${w.total_heat_score}pt (言及数 ${(w.total_mentions || 0).toLocaleString()}件)">
              ${isPeak ? `<div style="font-size:9px;margin-bottom:2px;">🔥</div>` : ''}
              <div class="heat-bar" style="height:${hPct}%;background:${col};"></div>
            </div>
          `;
        }).join('');
      } else if (currentChartMode === 'monthly') {
        titleEl.textContent = '📅 月別言及総数集計チャート（2023年6月〜2026年12月：全43ヶ月）';
        subEl.textContent = '（バーの高さ＝月間総言及数 / 最高96,205件・2026年5月）';
        axisEl.innerHTML = `
          <span>2023.06 (4.5万件)</span>
          <span>2023.10 (3.5万件)</span>
          <span>2024.01 (5.4万件)</span>
          <span>2024.07 (4.3万件)</span>
          <span>2025.02 (5.3万件)</span>
          <span>2025.04 (4.6万件)</span>
          <span>2025.11 (4.9万件)</span>
          <span>2026.05 (9.6万件)</span>
          <span>2026.08 (8.9万件)</span>
          <span>2026.10 (5.6万件)</span>
          <span>2026.11 (8.3万件)</span>
          <span>2026.12 (4.3万件※)</span>
        `;
        chartEl.innerHTML = months.map(m => {
          const hPct = Math.max(8, Math.round((m.monthly_total_mentions / 100000) * 100));
          const isPeakMonth = m.monthly_total_mentions >= 50000;
          return `
            <div class="heat-bar-col" onclick="filterWeeklyByMonth('${escapeHtml(m.year_month)}')" title="${escapeHtml(m.month_label)} : 月間言及数 ${m.monthly_total_mentions.toLocaleString()}件 (週平均: ${m.avg_weekly_mentions.toLocaleString()}件/週) - ${escapeHtml(m.major_topics)}">
              ${isPeakMonth ? `<div style="font-size:9px;margin-bottom:2px;">🚀</div>` : ''}
              <div class="heat-bar" style="height:${hPct}%;background:${isPeakMonth ? '#f43f5e' : '#38bdf8'};"></div>
            </div>
          `;
        }).join('');
      } else if (currentChartMode === 'cumulative') {
        titleEl.textContent = '📈 累計言及数 成長推移チャート（連載開始〜最新131話：累計149.1万件）';
        subEl.textContent = '（バーの高さ＝連載開始からの累計言及数 / 149.1万件）';
        axisEl.innerHTML = `
          <span>2023.06 (2.6万)</span>
          <span>2024.01 (18万)</span>
          <span>2024.07 (36万)</span>
          <span>2025.01 (56万)</span>
          <span>2025.07 (75万)</span>
          <span>2026.01 (95万)</span>
          <span>2026.05 (112万)</span>
          <span>2026.10 (130万)</span>
          <span>2026.11 (144万)</span>
          <span>2026.12 (149.1万)</span>
        `;
        chartEl.innerHTML = weeks.map(w => {
          const hPct = Math.max(4, Math.round(((w.cumulative_mentions || 0) / 1500000) * 100));
          return `
            <div class="heat-bar-col" onclick="selectWeekDetail('${escapeHtml(w.week_id)}')" title="${escapeHtml(w.release_date)} : 累計 ${(w.cumulative_mentions || 0).toLocaleString()}件 (週次: ${(w.total_mentions || 0).toLocaleString()}件)">
              <div class="heat-bar" style="height:${hPct}%;background:#38bdf8;"></div>
            </div>
          `;
        }).join('');
      }
    }

    function renderMonthlySummaryTable() {
      const months = DB.monthly_mention_summary || [];
      const tbody = document.getElementById('monthly-mentions-tbody');
      if (!tbody) return;

      tbody.innerHTML = months.map(m => `
        <tr onclick="filterWeeklyByMonth('${escapeHtml(m.year_month)}')" style="cursor:pointer;">
          <td><strong style="color:#fff;">${escapeHtml(m.month_label)}</strong></td>
          <td style="white-space:nowrap;font-size:12px;">
            全${m.weeks_count}週（🟢${m.published_weeks}週 ／ 🟡${m.hiatus_weeks}週）
          </td>
          <td style="font-weight:800;font-size:14px;color:var(--accent-gold);text-align:right;">
            ${m.monthly_total_mentions.toLocaleString()} 件
          </td>
          <td style="font-size:12px;color:#bae6fd;text-align:right;">
            ${m.monthly_x_mentions.toLocaleString()} 件
          </td>
          <td style="font-size:12px;color:#fde68a;text-align:right;">
            ${m.monthly_review_mentions.toLocaleString()} 件
          </td>
          <td style="font-weight:700;font-size:12.5px;color:#6ee7b7;text-align:right;">
            ${m.avg_weekly_mentions.toLocaleString()} 件/週
          </td>
          <td style="font-size:11.5px;color:#fda4af;">${escapeHtml(m.peak_weekly_mentions)}</td>
          <td style="font-size:12px;color:#cbd5e1;text-align:right;font-weight:700;">
            ${m.cumulative_monthly_mentions.toLocaleString()} 件
          </td>
          <td style="font-size:12px;color:#cbd5e1;">${escapeHtml(m.major_topics)}</td>
        </tr>
      `).join('');
    }

    function renderHeatDashboard() {
      const weeks = DB.weekly_heat_timeline || [];
      const periods = DB.period_heat_summary || [];
      if (!weeks.length) return;

      // KPIs
      const pubWeeks = weeks.filter(w => w.pub_status.startsWith('🟢') || w.pub_status.startsWith('🟣'));
      const sagaWeeks = weeks.filter(w => w.pub_status.startsWith('🟠'));
      const hiatusWeeks = weeks.filter(w => w.pub_status.startsWith('🟡'));
      const reboundWeeks = weeks.filter(w => w.heat_and_hiatus_analysis.includes('休載明け本編再開スパイク'));

      const avg = arr => arr.length ? (arr.reduce((s, x) => s + x.total_heat_score, 0) / arr.length).toFixed(1) : '-';
      const avgM = arr => arr.length ? Math.round(arr.reduce((s, x) => s + (x.total_mentions || 0), 0) / arr.length).toLocaleString() : '-';

      const totM = weeks.reduce((s, x) => s + (x.total_mentions || 0), 0);
      const peakM = Math.max(...weeks.map(x => x.total_mentions || 0));

      const kpiTot = document.getElementById('kpi-total-mentions');
      if (kpiTot) kpiTot.textContent = `${totM.toLocaleString()} 件`;

      const kpiPeak = document.getElementById('kpi-peak-mentions');
      if (kpiPeak) kpiPeak.textContent = `${peakM.toLocaleString()} 件/週`;

      const kpiPub = document.getElementById('kpi-pub-heat');
      if (kpiPub) kpiPub.textContent = `平均 ${avg(pubWeeks)} pt`;
      const kpiPubSub = document.getElementById('kpi-pub-sub');
      if (kpiPubSub) kpiPubSub.textContent = `週平均 ${avgM(pubWeeks)} 件（木曜0時のDAYS・Xリアタイ実況が牽引）`;

      const kpiSaga = document.getElementById('kpi-saga-heat');
      if (kpiSaga) kpiSaga.textContent = `平均 ${avg(sagaWeeks)} pt`;
      const kpiSagaSub = document.getElementById('kpi-saga-sub');
      if (kpiSagaSub) kpiSagaSub.textContent = `週平均 ${avgM(sagaWeeks)} 件（佐賀駅書店3時間完売で全国ニュース化）`;

      // Render chart
      renderHeatChart();

      // Default select the Teradaya or SagaDawn peak week
      selectWeekDetail('W033');

      // Render 14 Periods summary table
      const pTbody = document.getElementById('period-heat-tbody');
      pTbody.innerHTML = periods.map(p => {
        const arcCode = p.story_arc.split(':')[0];
        const pMentions = (p.total_period_mentions || 0).toLocaleString();
        const pAvgMentions = (p.avg_weekly_mentions || 0).toLocaleString();
        return `
          <tr onclick="filterWeeklyByArc('${escapeHtml(arcCode)}')" style="cursor:pointer;">
            <td><strong>${escapeHtml(p.period_id)}</strong></td>
            <td><strong style="color:#fff;">${escapeHtml(p.story_arc)}</strong></td>
            <td style="white-space:nowrap;font-size:11.5px;color:#94a3b8;">${escapeHtml(p.date_range)}</td>
            <td style="white-space:nowrap;">
              全${p.total_weeks}週 （🟢<strong style="color:#6ee7b7;">${p.published_weeks}週</strong> ／ 🟡<strong style="color:#fde68a;">${p.hiatus_weeks}週</strong> ｜ ${escapeHtml(p.hiatus_ratio)}）
            </td>
            <td style="font-weight:800;font-size:14px;color:#fff;text-align:right;">${pMentions} 件</td>
            <td style="font-weight:700;font-size:13px;color:var(--accent-gold);text-align:right;">${pAvgMentions} 件/週</td>
            <td style="font-weight:800;font-size:14px;color:var(--accent-gold);text-align:center;">${p.avg_total_heat} pt</td>
            <td style="white-space:nowrap;font-size:11.5px;">
              🟢掲載平均: <strong>${p.avg_published_heat}pt</strong><br>
              🟡休載平均: <strong>${p.avg_hiatus_heat}pt</strong>
            </td>
            <td style="font-size:11.5px;color:#fda4af;font-weight:700;">${escapeHtml(p.peak_heat_info)}</td>
            <td style="font-size:12px;color:#cbd5e1;">${escapeHtml(p.period_analysis)}</td>
          </tr>
        `;
      }).join('');

      renderMonthlySummaryTable();
      renderWeeklyHeatTable();
    }

    // -------------------------------------------------------------------------
    // TAB 1: READER PERSONAS & CONVERSION FUNNEL
    // -------------------------------------------------------------------------
    function renderReaderPersonas() {
      const personas = DB.reader_personas || [];
      const funnel = DB.reader_conversion_funnel || [];

      // Funnel Cards
      const fContainer = document.getElementById('funnel-cards-container');
      if (fContainer) {
        fContainer.innerHTML = funnel.map((f, i) => `
          <div style="background:rgba(15,22,35,0.7);border:1px solid var(--border-subtle);border-radius:8px;padding:12px;display:flex;flex-direction:column;justify-content:space-between;">
            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                <span class="badge ${i === 0 ? 'gold' : (i < 3 ? 'blue' : 'emerald')}">Step ${i+1}</span>
                <span style="font-weight:800;color:var(--accent-gold);font-size:14px;">通過率 ${escapeHtml(f.retention_rate_pct)}</span>
              </div>
              <strong style="color:#fff;font-size:12.5px;display:block;margin-bottom:4px;">${escapeHtml(f.phase_name.split('】')[1] || f.phase_name)}</strong>
              <div style="font-size:11px;color:#94a3b8;margin-bottom:6px;">📖 ${escapeHtml(f.target_volumes)}</div>
              <div style="font-size:11.5px;color:#cbd5e1;line-height:1.4;margin-bottom:6px;">${escapeHtml(f.reader_psychology)}</div>
            </div>
            <div style="font-size:11px;background:rgba(0,0,0,0.3);padding:6px;border-radius:4px;border-left:2px solid var(--accent-emerald);">
              <strong style="color:#6ee7b7;">突破口:</strong> ${escapeHtml(f.critical_breakthrough)}
            </div>
          </div>
        `).join('');
      }

      // Personas Table
      const pTbody = document.getElementById('personas-tbody');
      if (pTbody) {
        pTbody.innerHTML = personas.map(p => `
          <tr>
            <td><strong>${escapeHtml(p.segment_id)}</strong></td>
            <td>
              <strong style="color:#fff;font-size:13px;">${escapeHtml(p.segment_name)}</strong><br>
              <span style="font-size:11px;color:#94a3b8;">${escapeHtml(p.demographics)}</span>
            </td>
            <td style="font-size:16px;font-weight:800;color:var(--accent-gold);text-align:center;white-space:nowrap;">
              ${p.audience_share_pct}%
            </td>
            <td style="font-size:11.5px;color:#bae6fd;">${escapeHtml(p.primary_media)}</td>
            <td style="font-size:12px;">${escapeHtml(p.demographics)}</td>
            <td style="font-size:12px;">${escapeHtml(p.entry_hook)}</td>
            <td style="font-size:12px;color:#6ee7b7;white-space:pre-line;">${escapeHtml(p.core_enthusiasm_points)}</td>
            <td style="font-size:12px;color:#fda4af;white-space:pre-line;">${escapeHtml(p.hesitation_or_churn_points)}</td>
            <td style="font-size:12px;color:#fde68a;">${escapeHtml(p.retention_driver)}</td>
            <td style="font-size:12px;color:#cbd5e1;">${escapeHtml(p.strategic_approach)}</td>
          </tr>
        `).join('');
      }
    }

    function exportTableData(type, mode) {
      if (type === 'personas') {
        const headers = ["セグメントID", "読者セグメント名", "推定シェア率(%)", "主な生息媒体・プラットフォーム", "読者デモグラフィック・属性", "作品への流入フック（きっかけ）", "最大熱狂ポイント（何が刺さっているか）", "躊躇・離脱懸念ポイント（何が壁か）", "読者定着の決定的要因", "今後のファン化・訴求アプローチ"];
        const keys = ["segment_id", "segment_name", "audience_share_pct", "primary_media", "demographics", "entry_hook", "core_enthusiasm_points", "hesitation_or_churn_points", "retention_driver", "strategic_approach"];
        triggerDownloadOrCopy("dandawn_reader_personas_7segments", headers, DB.reader_personas || [], keys, mode);
      } else if (type === 'funnel') {
        const headers = ["フェーズID", "読者心理変容フェーズ名", "対象単行本・エピソード", "読者の典型的な心理状態・読後感", "フェーズ通過率・定着率", "主な離脱要因・ふるい落とし壁", "次のフェーズへの突破口・ブレイクスルー"];
        const keys = ["phase_id", "phase_name", "target_volumes", "reader_psychology", "retention_rate_pct", "main_dropoff_reason", "critical_breakthrough"];
        triggerDownloadOrCopy("dandawn_reader_conversion_funnel", headers, DB.reader_conversion_funnel || [], keys, mode);
      } else if (type === 'weekly_heat') {
        const rows = getFilteredWeeklyHeat();
        const headers = ["週ID", "発売日（木曜）", "年月", "モーニング号数", "掲載・休載ステータス", "話数・休載種別", "掲載サブタイトル／休載詳細", "シリーズ・歴史章（時期）", "主要イベント・単行本・バズ契機", "推定週次総言及数(件)", "推定Xポスト数(件)", "推定レビュー数(件)", "累計言及数(件)", "総合熱量スコア(0-100)", "SNS・X熱量(0-100)", "書評・メディア熱量(0-100)", "DBエビデンス件数", "紐づくDBレコードID", "週次熱量・休載効果の分析メモ"];
        const keys = ["week_id", "release_date", "year_month", "morning_issue", "pub_status", "episode_label", "episode_or_hiatus_detail", "story_arc", "major_catalyst", "total_mentions", "estimated_x_mentions", "estimated_review_mentions", "cumulative_mentions", "total_heat_score", "sns_x_heat", "review_media_heat", "matched_evidence_count", "matched_evidence_ids", "heat_and_hiatus_analysis"];
        triggerDownloadOrCopy("dandawn_weekly_heat_and_mentions_183weeks", headers, rows, keys, mode);
      } else if (type === 'period_heat') {
        const headers = ["時期ID", "時期・シリーズ章名", "期間（開始日〜終了日）", "全週数", "掲載週数（スピンオフ含）", "休載・合併号週数", "休載・切替率", "期間総言及数(件)", "期間週平均言及数(件/週)", "期間平均熱量スコア", "掲載週平均熱量", "休載週平均熱量（単行本連動含）", "最大瞬間風速（ピーク熱量＆契機）", "時期別の熱量推移・休載運用の特徴と総括"];
        const keys = ["period_id", "story_arc", "date_range", "total_weeks", "published_weeks", "hiatus_weeks", "hiatus_ratio", "total_period_mentions", "avg_weekly_mentions", "avg_total_heat", "avg_published_heat", "avg_hiatus_heat", "peak_heat_info", "period_analysis"];
        triggerDownloadOrCopy("dandawn_period_arc_heat_and_mentions_summary", headers, DB.period_heat_summary || [], keys, mode);
      } else if (type === 'monthly_mentions') {
        const headers = ["年月ID", "年月表示", "木曜週数", "掲載週数", "休載・休刊週数", "月間総言及数(件)", "月間Xポスト数(件)", "月間書評・レビュー数(件)", "週平均言及数(件/週)", "月間最大週間言及数", "累計言及数(件)", "主要トピック・新刊・イベント"];
        const keys = ["year_month", "month_label", "weeks_count", "published_weeks", "hiatus_weeks", "monthly_total_mentions", "monthly_x_mentions", "monthly_review_mentions", "avg_weekly_mentions", "peak_weekly_mentions", "cumulative_monthly_mentions", "major_topics"];
        triggerDownloadOrCopy("dandawn_monthly_mentions_and_growth_43months", headers, DB.monthly_mention_summary || [], keys, mode);
      } else if (type === 'evidence') {
        const headers = ["要因ID", "種別（人気／改善点）", "要因・論点タイトル", "分析カテゴリ", "根拠レコード件数", "言及されている媒体の内訳", "根拠レコードID一覧", "具体的な内容・背景分析", "今後の活用・改善アクション示唆"];
        const keys = ["factor_id", "factor_type", "factor_name", "category", "evidence_count", "supporting_media_breakdown", "supporting_record_ids", "description", "strategic_implication"];
        triggerDownloadOrCopy("dandawn_evidence_matrix", headers, DB.evidence_matrix, keys, mode);
      } else if (type === 'history') {
        const headers = ["イベントID", "歴史イベント名", "発生年", "収録巻", "一般的な歴史通説・教科書の記述", "『だんドーン』での描かれ方・泰三子史観の独自解釈", "主要関連キャラクター"];
        const keys = ["event_id", "event_name", "year", "volumes", "textbook_view", "dandawn_interpretation", "key_characters"];
        triggerDownloadOrCopy("dandawn_historical_events", headers, DB.historical_events, keys, mode);
      } else if (type === 'volumes') {
        const headers = ["巻ID", "巻数", "発売日", "ISBN", "表紙キャラクター", "収録話数", "時代区分", "描かれている歴史イベント", "あらすじ", "読者の反響・評価ポイント"];
        const keys = ["vol_id", "volume_number", "release_date", "isbn", "cover_character", "episodes_range", "historical_era", "historical_events", "synopsis", "reader_reception"];
        triggerDownloadOrCopy("dandawn_volumes", headers, DB.volumes, keys, mode);
      } else if (type === 'episodes') {
        const rows = getFilteredEpisodes();
        const headers = ["通し番号", "話数表記", "サブタイトル", "収録巻", "描かれている歴史イベント・内容"];
        const keys = ["ep_num", "episode_label", "subtitle", "volume", "historical_context"];
        triggerDownloadOrCopy("dandawn_episodes_all131", headers, rows, keys, mode);
      } else if (type === 'media') {
        const headers = ["ID", "種別", "公開・開催日", "タイトル・企画名", "登壇者・関係者", "内容詳細・要約", "関連URL"];
        const keys = ["media_id", "type", "date", "title", "participants", "summary", "url"];
        triggerDownloadOrCopy("dandawn_interviews_and_media", headers, DB.media_and_interviews, keys, mode);
      }
    }

    // Password Authentication Gate Logic (SHA-256)
    const AUTH_HASH = "35530f407f52205d37026db2711c4c0c87528443397434372cab4918d6d51e77";
    const AUTH_STORAGE_KEY = "dandawn_gate_token";

    async function sha256(str) {
      const buffer = new TextEncoder().encode(str);
      const digest = await crypto.subtle.digest("SHA-256", buffer);
      return Array.from(new Uint8Array(digest))
        .map(b => b.toString(16).padStart(2, "0"))
        .join("");
    }

    function checkAuthOnLoad() {
      try {
        const saved = localStorage.getItem(AUTH_STORAGE_KEY);
        if (saved === AUTH_HASH) {
          const modal = document.getElementById("auth-gate-modal");
          if (modal) modal.style.display = "none";
        }
      } catch (e) {
        console.warn("localStorage check error:", e);
      }
    }

    async function handleAuthSubmit(e) {
      if (e) e.preventDefault();
      const input = document.getElementById("auth-pwd-input");
      const err = document.getElementById("auth-error");
      const pwd = (input ? input.value : "").trim();
      if (!pwd) return;

      const hash = await sha256(pwd);
      if (hash === AUTH_HASH) {
        try {
          localStorage.setItem(AUTH_STORAGE_KEY, hash);
        } catch (e) {}
        const modal = document.getElementById("auth-gate-modal");
        if (modal) modal.style.display = "none";
        if (err) err.style.display = "none";
      } else {
        if (err) err.style.display = "block";
        if (input) {
          input.value = "";
          input.focus();
        }
      }
    }

    function lockDashboard() {
      try {
        localStorage.removeItem(AUTH_STORAGE_KEY);
      } catch (e) {}
      const modal = document.getElementById("auth-gate-modal");
      const input = document.getElementById("auth-pwd-input");
      const err = document.getElementById("auth-error");
      if (err) err.style.display = "none";
      if (input) input.value = "";
      if (modal) modal.style.display = "flex";
      setTimeout(() => { if (input) input.focus(); }, 100);
    }

    // Initialize
    checkAuthOnLoad();
    renderHeatDashboard();
    renderReaderPersonas();
    renderMentions();
    renderEvidenceMatrix();
    renderCharacters();
    renderHistoryEvents();
    renderVolumes();
    renderEpisodes();
    renderMedia();
  </script>
</body>
</html>
"""

html_out = HTML_TEMPLATE.replace("__DB_JSON_PLACEHOLDER__", db_json_str)

with open(OUTPUT_HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html_out)

print(f"[HTML] Successfully generated v3.0 Web Viewer: {OUTPUT_HTML_PATH}")


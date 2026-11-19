#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate the standalone interactive Generative UI widget for dandawn heat timeline & mention volume.
"""

import json
import os

BASE_DIR = "/Users/NakazonoShingo/dandawn"
DATA_DIR = os.path.join(BASE_DIR, "data")
ARTIFACT_DIR = "/Users/NakazonoShingo/.gemini/antigravity/brain/240f004e-2950-4127-953d-05c3fc07b417"
OUTPUT_HTML_PATH = os.path.join(ARTIFACT_DIR, "dandawn_heat_timeline_widget.html")

with open(os.path.join(DATA_DIR, "weekly_heat_timeline.json"), "r", encoding="utf-8") as f:
    weekly = json.load(f)
with open(os.path.join(DATA_DIR, "period_heat_summary.json"), "r", encoding="utf-8") as f:
    periods = json.load(f)
with open(os.path.join(DATA_DIR, "monthly_mention_summary.json"), "r", encoding="utf-8") as f:
    monthly = json.load(f)
with open(os.path.join(DATA_DIR, "reader_personas.json"), "r", encoding="utf-8") as f:
    personas = json.load(f)
with open(os.path.join(DATA_DIR, "reader_conversion_funnel.json"), "r", encoding="utf-8") as f:
    funnel = json.load(f)

# Compact arrays for JavaScript
def status_to_int(st):
    if st.startswith("🟢"): return 0
    if st.startswith("🟣"): return 1
    if st.startswith("🟠"): return 2
    if st.startswith("🟡"): return 3
    return 4

weeks_data = []
for w in weekly:
    weeks_data.append([
        w["week_id"],
        w["release_date"],
        status_to_int(w["pub_status"]),
        w["episode_label"],
        w["story_arc"].split(":")[0],
        w["total_heat_score"],
        w["sns_x_heat"],
        w["review_media_heat"],
        w["major_catalyst"] if w["major_catalyst"] != "なし" else "",
        w["heat_and_hiatus_analysis"],
        w["total_mentions"],
        w["estimated_x_mentions"],
        w["estimated_review_mentions"],
        w["cumulative_mentions"]
    ])

periods_data = []
for p in periods:
    periods_data.append([
        p["period_id"],
        p["story_arc"],
        p["date_range"].replace("2023-", "'23.").replace("2024-", "'24.").replace("2025-", "'25.").replace("2026-", "'26."),
        f"全{p['total_weeks']}週 (掲載{p['published_weeks']}/休載{p['hiatus_weeks']})",
        p["avg_total_heat"],
        p["peak_heat_info"],
        p["total_period_mentions"],
        p["avg_weekly_mentions"],
        p["period_analysis"]
    ])

monthly_data = []
for m in monthly:
    monthly_data.append([
        m["year_month"],
        m["month_label"],
        m["monthly_total_mentions"],
        m["avg_weekly_mentions"],
        m["major_topics"],
        m["cumulative_monthly_mentions"],
        m["published_weeks"],
        m["hiatus_weeks"]
    ])

funnel_data = []
for f_item in funnel:
    funnel_data.append({
        "step": f_item["phase_id"],
        "name": f_item["phase_name"].split("】")[1] if "】" in f_item["phase_name"] else f_item["phase_name"],
        "vol": f_item["target_volumes"],
        "rate": f_item["retention_rate_pct"],
        "psycho": f_item["reader_psychology"],
        "key": f_item["critical_breakthrough"]
    })

personas_data = []
for p_item in personas:
    personas_data.append({
        "id": p_item["segment_id"],
        "name": p_item["segment_name"],
        "share": f"{p_item['audience_share_pct']}%",
        "media": p_item["primary_media"],
        "points": p_item["core_enthusiasm_points"]
    })

weeks_json = json.dumps(weeks_data, ensure_ascii=False)
periods_json = json.dumps(periods_data, ensure_ascii=False)
monthly_json = json.dumps(monthly_data, ensure_ascii=False)
funnel_json = json.dumps(funnel_data, ensure_ascii=False)
personas_json = json.dumps(personas_data, ensure_ascii=False)

html_code = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>『だんドーン』統合ダッシュボード（言及数・熱量・読者分析）</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-3">
  <div class="bg-[var(--card)] text-[var(--foreground)] border border-[var(--border)] rounded-xl p-4 shadow-sm">
    <!-- Header & Mode Switch -->
    <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--border)]">
      <div>
        <div class="flex items-center gap-2">
          <span class="px-2 py-0.5 rounded-full text-xs font-bold bg-rose-500/20 text-rose-400 border border-rose-500/40">言及数・熱量ダッシュボード</span>
          <h2 class="text-base font-bold text-[var(--foreground)]">『だんドーン』言及数ボリューム推移＆熱量・読者分析</h2>
        </div>
        <p class="text-xs text-[var(--muted-foreground)] mt-0.5">
          全180週・累計143.8万件の言及数推移と、7大読者層の受容プロセスを可視化（2026.11最新）
        </p>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button id="btn-chart-mentions" onclick="setChartType('mentions')" class="px-2.5 py-1 rounded-lg text-xs font-bold bg-rose-600 text-white shadow-sm">
          💬 週次言及数 (180週)
        </button>
        <button id="btn-chart-heat" onclick="setChartType('heat')" class="px-2.5 py-1 rounded-lg text-xs font-bold bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)]">
          🔥 熱量スコア (0-100)
        </button>
        <button id="btn-chart-monthly" onclick="setChartType('monthly')" class="px-2.5 py-1 rounded-lg text-xs font-bold bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)]">
          📅 月別言及数 (42ヶ月)
        </button>
        <button id="btn-mode-period" onclick="setMode('period')" class="px-2.5 py-1 rounded-lg text-xs font-bold bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)]">
          📊 時期別 (15期)
        </button>
        <button id="btn-mode-readers" onclick="setMode('readers')" class="px-2.5 py-1 rounded-lg text-xs font-bold bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)]">
          👥 読者ファンネル
        </button>
      </div>
    </div>

    <!-- KPI Strip -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 my-2.5">
      <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2">
        <div class="text-xs text-[var(--muted-foreground)]">💬 全期間 累計総言及数</div>
        <div class="text-sm font-extrabold text-amber-400">1,438,200 件</div>
        <div class="text-xs text-[var(--muted-foreground)]">Xポスト・書評・電子書店総計</div>
      </div>
      <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2">
        <div class="text-xs text-[var(--muted-foreground)]">🚀 最大週間言及数（ピーク週）</div>
        <div class="text-sm font-extrabold text-rose-400">39,200 件/週</div>
        <div class="text-xs text-[var(--muted-foreground)]">第128話「坂本龍馬という男」Xトレンド入り</div>
      </div>
      <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2">
        <div class="text-xs text-[var(--muted-foreground)]">📕 単行本発売週 平均言及数</div>
        <div class="text-sm font-extrabold text-emerald-400">24,500 件/週</div>
        <div class="text-xs text-[var(--muted-foreground)]">第13巻（12月22日発売）予約受付中</div>
      </div>
      <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg px-3 py-2">
        <div class="text-xs text-[var(--muted-foreground)]">🟠 本編休載×さがドーン集中連載</div>
        <div class="text-sm font-extrabold text-orange-400">平均 26,400 件</div>
        <div class="text-xs text-[var(--muted-foreground)]">佐賀駅書店で開店3時間完売</div>
      </div>
    </div>

    <!-- VIEW 1: WEEKLY & MONTHLY BARS -->
    <div id="view-bars">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-2">
        <div class="flex flex-wrap items-center gap-1.5" id="filter-btn-group">
          <button onclick="setFilter('ALL')" id="flt-ALL" class="px-2 py-0.5 rounded text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40">全180週</button>
          <button onclick="setFilter('HIATUS')" id="flt-HIATUS" class="px-2 py-0.5 rounded text-xs font-semibold bg-[var(--background)] text-[var(--muted-foreground)] border border-[var(--border)]">🟡🟠⚪ 休載・特編のみ (50週)</button>
          <button onclick="setFilter('PEAK')" id="flt-PEAK" class="px-2 py-0.5 rounded text-xs font-semibold bg-[var(--background)] text-[var(--muted-foreground)] border border-[var(--border)]">🔥 特大ピーク週のみ (28週)</button>
        </div>
        <div class="flex flex-wrap items-center gap-3 text-xs text-[var(--muted-foreground)]" id="chart-legend">
          <span><span class="inline-block w-2.5 h-2.5 rounded-sm bg-emerald-500 mr-1"></span>本編(129)</span>
          <span><span class="inline-block w-2.5 h-2.5 rounded-sm bg-purple-500 mr-1"></span>番外(1)</span>
          <span><span class="inline-block w-2.5 h-2.5 rounded-sm bg-orange-500 mr-1"></span>さがドーン(5)</span>
          <span><span class="inline-block w-2.5 h-2.5 rounded-sm bg-amber-400 mr-1"></span>計画休載(31)</span>
          <span><span class="inline-block w-2.5 h-2.5 rounded-sm bg-slate-500 mr-1"></span>合併号(14)</span>
        </div>
      </div>
      <div id="bars-box" class="flex items-end gap-[1.5px] h-36 px-2 pt-5 pb-1.5 bg-[var(--background)] border border-[var(--border)] rounded-lg overflow-x-auto"></div>
      <div id="axis-labels" class="flex justify-between text-[11px] text-[var(--muted-foreground)] px-2 mt-1">
        <span>2023.06 (2.6万)</span>
        <span>2024.01 (3.5万)</span>
        <span>2024.07 (2.1万)</span>
        <span>2025.02 (3.2万)</span>
        <span>2025.11 (3.0万)</span>
        <span>2026.05 (3.3万)</span>
        <span>2026.08 (3.5万)</span>
        <span>2026.10 (2.9万)</span>
      </div>
      <div id="week-detail" class="mt-2.5 p-3 rounded-lg bg-[var(--background)] border border-[var(--border)]"></div>
    </div>

    <!-- VIEW 2: 14 PERIODS COMPARISON -->
    <div id="view-period" class="hidden">
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-64 overflow-y-auto pr-1" id="period-grid"></div>
    </div>

    <!-- VIEW 3: READER PERSONAS & CONVERSION FUNNEL -->
    <div id="view-readers" class="hidden">
      <!-- 5-Stage Funnel Horizontal Bar -->
      <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-3 mb-3">
        <h4 class="text-xs font-bold text-[var(--foreground)] mb-2">🔄 巻別・読者心理変容ファンネル（なぜ3〜4巻で生涯ベスト漫画に化けるのか？）</h4>
        <div class="grid grid-cols-1 sm:grid-cols-5 gap-2" id="funnel-grid"></div>
      </div>
      <!-- 7 Personas Mini Grid -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-56 overflow-y-auto pr-1" id="personas-grid"></div>
    </div>
  </div>

  <script>
    const WEEKS = {weeks_json};
    const PERIODS = {periods_json};
    const MONTHS = {monthly_json};
    const FUNNELS = {funnel_json};
    const PERSONAS = {personas_json};

    const STATUS_META = [
      {{ label: "🟢 本編掲載", color: "#10b981", badge: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40" }},
      {{ label: "🟣 番外長州編", color: "#a855f7", badge: "bg-purple-500/20 text-purple-300 border-purple-500/40" }},
      {{ label: "🟠 さがドーン集中連載", color: "#f97316", badge: "bg-orange-500/20 text-orange-300 border-orange-500/40" }},
      {{ label: "🟡 計画休載・イラスト", color: "#eab308", badge: "bg-amber-500/20 text-amber-300 border-amber-500/40" }},
      {{ label: "⚪ 雑誌合併号休刊", color: "#64748b", badge: "bg-slate-500/20 text-slate-300 border-slate-500/40" }}
    ];

    let currentChartType = 'mentions'; // 'mentions', 'heat', 'monthly'
    let currentFilter = 'ALL';
    let selectedIdx = 32;

    function setChartType(type) {{
      currentChartType = type;
      document.getElementById('view-bars').classList.remove('hidden');
      document.getElementById('view-period').classList.add('hidden');
      document.getElementById('view-readers').classList.add('hidden');

      const btnM = document.getElementById('btn-chart-mentions');
      const btnH = document.getElementById('btn-chart-heat');
      const btnMo = document.getElementById('btn-chart-monthly');
      const btnP = document.getElementById('btn-mode-period');
      const btnR = document.getElementById('btn-mode-readers');

      [btnM, btnH, btnMo, btnP, btnR].forEach(b => {{
        b.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)]';
      }});

      if (type === 'mentions') btnM.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-rose-600 text-white shadow-sm';
      if (type === 'heat') btnH.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-amber-600 text-white shadow-sm';
      if (type === 'monthly') btnMo.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-sky-600 text-white shadow-sm';

      renderBars();
    }}

    function setMode(mode) {{
      const btnM = document.getElementById('btn-chart-mentions');
      const btnH = document.getElementById('btn-chart-heat');
      const btnMo = document.getElementById('btn-chart-monthly');
      const btnP = document.getElementById('btn-mode-period');
      const btnR = document.getElementById('btn-mode-readers');

      [btnM, btnH, btnMo, btnP, btnR].forEach(b => {{
        b.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-[var(--background)] text-[var(--foreground)] border border-[var(--border)]';
      }});

      if (mode === 'period') {{
        document.getElementById('view-bars').classList.add('hidden');
        document.getElementById('view-period').classList.remove('hidden');
        document.getElementById('view-readers').classList.add('hidden');
        btnP.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-rose-600 text-white shadow-sm';
        renderPeriods();
      }} else if (mode === 'readers') {{
        document.getElementById('view-bars').classList.add('hidden');
        document.getElementById('view-period').classList.add('hidden');
        document.getElementById('view-readers').classList.remove('hidden');
        btnR.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-rose-600 text-white shadow-sm';
        renderReaders();
      }}
    }}

    function setFilter(flt) {{
      currentFilter = flt;
      ['ALL', 'HIATUS', 'PEAK'].forEach(f => {{
        const b = document.getElementById('flt-' + f);
        if (f === flt) {{
          b.className = 'px-2 py-0.5 rounded text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40';
        }} else {{
          b.className = 'px-2 py-0.5 rounded text-xs font-semibold bg-[var(--background)] text-[var(--muted-foreground)] border border-[var(--border)]';
        }}
      }});
      renderBars();
    }}

    function selectWeek(idx) {{
      selectedIdx = idx;
      const w = WEEKS[idx];
      const st = STATUS_META[w[2]];
      const d = document.getElementById('week-detail');
      const totalM = (w[10] || 0).toLocaleString();
      const xM = (w[11] || 0).toLocaleString();
      const revM = (w[12] || 0).toLocaleString();
      const cumM = (w[13] || 0).toLocaleString();

      d.innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border)] pb-2">
          <div class="flex items-center gap-2">
            <span class="px-2 py-0.5 rounded text-xs font-bold border ${{st.badge}}">${{st.label}}</span>
            <span class="text-sm font-extrabold text-[var(--foreground)]">${{w[0]}} ｜ 📅 ${{w[1]}}</span>
            <span class="text-xs font-bold text-amber-400">${{w[3]}} （${{w[4]}}）</span>
          </div>
          <div class="text-right">
            <div class="text-xs font-bold text-amber-400">
              💬 言及数: <span class="text-sm font-extrabold text-white">${{totalM}}</span> 件
              <span class="text-xs text-rose-400 ml-2">🔥 熱量: ${{w[5]}}pt</span>
            </div>
            <div class="text-[11px] text-[var(--muted-foreground)]">
              X: <span class="text-sky-300">${{xM}}</span> 件 ｜ 評・記事: <span class="text-amber-200">${{revM}}</span> 件 ｜ 累計: <span class="text-emerald-300">${{cumM}}</span> 件
            </div>
          </div>
        </div>
        ${{w[8] ? `<div class="text-xs font-bold text-amber-300 mt-1.5">🎯 特大契機：${{w[8]}}</div>` : ''}}
        <div class="text-xs text-[var(--muted-foreground)] mt-1 leading-relaxed">📝 ${{w[9]}}</div>
      `;
      renderBars();
    }}

    function renderBars() {{
      const box = document.getElementById('bars-box');
      const axis = document.getElementById('axis-labels');

      if (currentChartType === 'monthly') {{
        axis.innerHTML = `
          <span>2023.06 (4.5万)</span>
          <span>2024.01 (5.4万)</span>
          <span>2024.07 (4.3万)</span>
          <span>2025.02 (5.3万)</span>
          <span>2025.11 (4.9万)</span>
          <span>2026.05 (9.6万)</span>
          <span>2026.08 (8.9万)</span>
          <span>2026.10 (5.6万)</span>
        `;
        box.innerHTML = MONTHS.map((m, idx) => {{
          const hPct = Math.max(8, Math.round((m[2] / 100000) * 100));
          const isPeak = m[2] >= 50000;
          return `
            <div onclick="alert('${{m[1]}}: 月間言及数 ${{m[2].toLocaleString()}}件 (週平均: ${{m[3].toLocaleString()}}件/週)\\n主要トピック: ${{m[4]}}')"
                 title="${{m[1]}} : 月間言及数 ${{m[2].toLocaleString()}}件 (週平均: ${{m[3].toLocaleString()}}件) - ${{m[4]}}"
                 class="flex-1 min-w-[7px] h-full flex flex-col justify-end items-center cursor-pointer group">
              <div style="height:${{hPct}}%;background:${{isPeak ? '#f43f5e' : '#38bdf8'}};"
                   class="w-full rounded-t-sm transition-all group-hover:brightness-125"></div>
            </div>
          `;
        }}).join('');
        return;
      }}

      axis.innerHTML = `
        <span>2023.06 (2.6万件 / 96pt)</span>
        <span>2024.01 (3.5万件 / 97pt)</span>
        <span>2024.07 (2.1万件 / 95pt)</span>
        <span>2025.02 (3.2万件 / 98pt)</span>
        <span>2025.11 (3.0万件 / 99pt)</span>
        <span>2026.05 (3.3万件 / 97pt)</span>
        <span>2026.08 (3.5万件 / 99pt)</span>
        <span>2026.10 (2.9万件 / 97pt)</span>
      `;

      box.innerHTML = WEEKS.map((w, idx) => {{
        const st = STATUS_META[w[2]];
        const isHiatusOrSp = w[2] !== 0 && w[2] !== 1;
        const isPeak = Boolean(w[8]);
        let dim = false;
        if (currentFilter === 'HIATUS' && !isHiatusOrSp) dim = true;
        if (currentFilter === 'PEAK' && !isPeak) dim = true;
        const isSel = idx === selectedIdx;
        const opacity = dim ? '0.22' : '1';
        const outline = isSel ? '2px solid #f43f5e' : 'none';

        let heightPct = 0;
        if (currentChartType === 'mentions') {{
          heightPct = Math.max(6, Math.round(((w[10] || 0) / 36000) * 100));
        }} else {{
          heightPct = Math.max(12, w[5]);
        }}

        return `
          <div onclick="selectWeek(${{idx}})" title="${{w[1]}} ${{w[3]}} : 言及数 ${{(w[10] || 0).toLocaleString()}}件 (熱量 ${{w[5]}}pt)"
               class="flex-1 min-w-[4px] h-full flex flex-col justify-end items-center cursor-pointer group"
               style="opacity:${{opacity}};">
            <div style="height:${{heightPct}}%;background:${{st.color}};outline:${{outline}};"
                 class="w-full rounded-t-sm transition-all group-hover:brightness-125"></div>
          </div>
        `;
      }}).join('');
    }}

    function renderPeriods() {{
      const grid = document.getElementById('period-grid');
      grid.innerHTML = PERIODS.map(p => `
        <div class="bg-[var(--background)] border border-[var(--border)] rounded-lg p-2.5 flex flex-col justify-between">
          <div class="flex items-center justify-between gap-2">
            <span class="text-xs font-bold text-[var(--foreground)]">${{p[1]}}</span>
            <span class="text-xs font-extrabold text-amber-400">${{p[4]}}pt</span>
          </div>
          <div class="flex items-center justify-between text-xs text-[var(--muted-foreground)] mt-1">
            <span>📅 ${{p[2]}}</span>
            <span>💬 総言及: <strong class="text-white">${{p[6].toLocaleString()}}件</strong> (週均 ${{p[7].toLocaleString()}}件)</span>
          </div>
          <div class="w-full h-1.5 bg-slate-700/50 rounded-full overflow-hidden mt-1.5">
            <div class="h-full bg-rose-500 rounded-full" style="width:${{p[4]}}%;"></div>
          </div>
          <div class="text-xs text-rose-300 font-semibold mt-1">🏆 ピーク: ${{p[5]}}</div>
        </div>
      `).join('');
    }}

    function renderReaders() {{
      const fGrid = document.getElementById('funnel-grid');
      fGrid.innerHTML = FUNNELS.map(f => `
        <div class="bg-[var(--card)] border border-[var(--border)] rounded p-2 flex flex-col justify-between">
          <div>
            <div class="flex justify-between items-center text-xs mb-1">
              <span class="px-1.5 py-0.2 rounded bg-rose-500/20 text-rose-300 font-bold text-[11px]">${{f.step}}</span>
              <span class="text-amber-400 font-extrabold text-xs">通過率 ${{f.rate}}</span>
            </div>
            <strong class="text-xs text-[var(--foreground)] block">${{f.name}}</strong>
            <span class="text-[11px] text-[var(--muted-foreground)] block">${{f.vol}}</span>
            <p class="text-[11px] text-[var(--muted-foreground)] mt-1 leading-tight">${{f.psycho}}</p>
          </div>
          <div class="text-[11px] text-emerald-400 bg-[var(--background)] p-1 rounded mt-1.5 leading-tight">
            💡 <strong>突破口:</strong> ${{f.key}}
          </div>
        </div>
      `).join('');

      const pGrid = document.getElementById('personas-grid');
      pGrid.innerHTML = PERSONAS.map(p => `
        <div class="bg-[var(--background)] border border-[var(--border)] rounded p-2.5 flex flex-col justify-between">
          <div class="flex items-start justify-between gap-2">
            <div>
              <span class="text-xs font-bold text-sky-400">${{p.id}}</span>
              <strong class="text-xs text-[var(--foreground)] ml-1">${{p.name}}</strong>
            </div>
            <span class="text-xs font-extrabold text-amber-400">${{p.share}}</span>
          </div>
          <div class="text-[11px] text-[var(--muted-foreground)] mt-0.5">生息媒体: ${{p.media}}</div>
          <div class="text-xs text-emerald-300 mt-1.5 bg-[var(--card)] p-1.5 rounded">
            🔥 <strong>刺さり所:</strong> ${{p.points}}
          </div>
        </div>
      `).join('');
    }}

    renderBars();
    selectWeek(32);
    renderPeriods();
    renderReaders();
  </script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUTPUT_HTML_PATH), exist_ok=True)
with open(OUTPUT_HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html_code)

print(f"[Widget] Successfully updated: {OUTPUT_HTML_PATH}")

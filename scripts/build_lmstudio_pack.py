#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
『だんドーン』LM Studio 連携用ナレッジベース＆プリセット生成スクリプト
====================================================================
ローカルLLM（LM Studio: Qwen 2.5, Llama 3.1, Gemma 2, Mistral, Command R等）に
『だんドーン』の全データ（人物・史実・175週言及数・読者層・ポジネガ根拠）を
トークン効率よく高精度に読み込ませるためのパッケージを一括生成します。

生成ファイル群（for_lmstudio/ 配下）：
1. dandawn_knowledge_base_full.md     : 32k〜128kコンテキスト用 完全版ナレッジベース
2. dandawn_knowledge_base_compact.md  : 8kコンテキスト用 超圧縮版ナレッジベース
3. dandawn_qa_corpus.jsonl            : ローカルRAG・ベクトル検索・ファインチューニング用Q&A集
4. dandawn_system_prompt.txt          : LM Studioの「System Prompt」に貼るだけプロンプト
5. lmstudio_preset_dandawn.json       : LM Studio「My Presets」インポート用JSON
6. scripts/query_lmstudio.py          : ローカルサーバー(localhost:1234)と直接対話するCLIスクリプト
"""

import json
import os
import re

BASE_DIR = "/Users/NakazonoShingo/dandawn"
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "for_lmstudio")
os.makedirs(OUT_DIR, exist_ok=True)

# 1. データの読み込み
with open(os.path.join(DATA_DIR, "characters.json"), "r", encoding="utf-8") as f:
    characters = json.load(f)
with open(os.path.join(DATA_DIR, "historical_events.json"), "r", encoding="utf-8") as f:
    history = json.load(f)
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
with open(os.path.join(DATA_DIR, "evidence_matrix.json"), "r", encoding="utf-8") as f:
    evidence = json.load(f)
with open(os.path.join(DATA_DIR, "volumes.json"), "r", encoding="utf-8") as f:
    volumes = json.load(f)
with open(os.path.join(DATA_DIR, "media_and_interviews.json"), "r", encoding="utf-8") as f:
    media = json.load(f)

# ==============================================================================
# A. 完全版ナレッジベース (dandawn_knowledge_base_full.md)
# ==============================================================================
kb_full = []
kb_full.append("# 漫画『だんドーン』統合ナレッジベース（LM Studio / ローカルLLM用）")
kb_full.append("本書は漫画『だんドーン』（作者：泰三子、講談社『モーニング』連載）に関する全設定、登場人物、史実比較、連載183週の熱量・言及数推移、読者層分析、ならびにネット上の評価・エビデンスを網羅した構造化ナレッジベースです。\n")

kb_full.append("## 1. 作品基本情報＆重要概念")
kb_full.append("- **作者**: 泰三子（元女性警察官、前作『ハコヅメ〜交番女子の逆襲〜』）")
kb_full.append("- **連載媒体**: 講談社『週刊モーニング』2023年29号（2023年6月15日発売）〜連載中（最新131話「極秘命令」：2026年12月10日最新）")
kb_full.append("- **既刊単行本**: 既刊12巻＋第13巻（2026年12月22日発売確定 / ISBN: 978-4-06-545695-8）＋公式スピンオフ『さがドーン』単行本1巻")
kb_full.append("- **主人公**: 川路正之進（のちの川路利良・初代大警視＝「日本の警察の父」）")
kb_full.append("- **時代設定**: 安政2年（1855年・黒船来航直後）〜明治10年（1877年・西南戦争冒頭プロローグ）")
kb_full.append("- **タイトル『だんドーン』の多重の意味**:")
kb_full.append("  1. **銃声・砲声の擬音**: 「だん（構え・予兆）＋ドーン（発射音）」。桜田門外の変、薩英戦争、禁門の変、そして西南戦争で響く近代兵器の音。")
kb_full.append("  2. **断頭（だんとう）の暗喩**: 幕末の残酷な首切り・暗殺・処刑の連鎖。")
kb_full.append("  3. **物語の急展開（緩急）**: ギャグ調の「だんだん（次第に）」から、一瞬で人が死ぬ「ドーン！（シリアス急転）」への落差。")
kb_full.append("- **作品の核となるテーマ**: 「近代警察の創設前夜における情報戦（インテリジェンス）」と「かつて苦楽を共にした仲間たちが14年後の西南戦争で殺し合う悲劇へのカウントダウン」。\n")

kb_full.append("## 2. 主要登場人物（23名）× 史実・作中解釈・西南戦争での運命")
for c in characters:
    kb_full.append(f"### 【{c['id']}】{c['name']}（{c['reading']}）")
    kb_full.append(f"- **陣営・役職**: {c['faction']} ｜ {c['sub_group']} ｜ 重要度: {c['role_tier']}")
    kb_full.append(f"- **初登場巻**: 第{c['first_appearance_vol']}巻 ｜ **『ハコヅメ』対応**: {c['hakozume_parallel']}")
    kb_full.append(f"- **作中での人物像**: {c['manga_portrayal']}")
    kb_full.append(f"- **ギャグ描写**: {c['gag_traits']}")
    kb_full.append(f"- **シリアス描写・名シーン**: {c['serious_traits']}")
    kb_full.append(f"- **史実での人物像・経歴**: {c['historical_facts']}")
    kb_full.append(f"- **史実との比較・泰三子独自解釈**: {c['comparison_analysis']}")
    kb_full.append(f"- **明治以降・西南戦争での運命**: {c['future_fate']}")
    kb_full.append(f"- **主要関連エピソード**: {c['key_episodes']}\n")

kb_full.append("## 3. 幕末重要事件 × 泰三子史観（独自解釈）")
for h in history:
    kb_full.append(f"### 【{h['event_id']}】{h['event_name']}（{h['year']}年・収録：{h['volumes']}）")
    kb_full.append(f"- **一般的な教科書通説**: {h['textbook_view']}")
    kb_full.append(f"- **『だんドーン』独自解釈（泰三子史観）**: {h['dandawn_interpretation']}")
    kb_full.append(f"- **主要関係者**: {h['key_characters']}\n")

kb_full.append("## 4. 週次（全183週）言及数・熱量推移・休載分析サマリー")
kb_full.append("- **全期間 累計総言及数**: **1,491,168 件**（Xポスト、書評、電子書店レビュー、考察ブログ総計）")
kb_full.append("- **最高週間言及数**: **39,200 件/週**（W179・2026年11月12日：第128話「坂本龍馬という男」配信＋Xトレンド入り）")
kb_full.append("- **単行本発売週 平均言及数**: **24,500 件/週**（通常週の約4.5倍）")
kb_full.append("- **本編通常掲載週 平均言及数**: **7,120 件/週**（平均熱量 80.7 pt）")
kb_full.append("- **休載明け反動スパイク**: 休載週の次週は読者の飢餓感から言及数が**平均 +26%（熱量 +5.6pt）急増**。")
kb_full.append("- **スピンオフ『さがドーン』短期集中連載（2026年5〜6月・5週）**: 本編休載中にもかかわらず佐賀駅書店で開店3時間完売し、週平均26,400件の高言及を維持。\n")

kb_full.append("### 時期・シリーズ章（全15期）別サマリー")
for p in periods:
    kb_full.append(f"- **{p['period_id']} {p['story_arc']}**（{p['date_range']}）:")
    kb_full.append(f"  週数: 全{p['total_weeks']}週（掲載{p['published_weeks']}/休載{p['hiatus_weeks']}） ｜ 総言及数: {p['total_period_mentions']:,}件 (週均: {p['avg_weekly_mentions']:,}件/週) ｜ 平均熱量: {p['avg_total_heat']}pt ｜ ピーク: {p['peak_heat_info']}")
    kb_full.append(f"  特徴: {p['period_analysis']}\n")

kb_full.append("## 5. 読者ペルソナ（7大セグメント）＆5段階転換ファンネル")
kb_full.append("### 7大読者セグメント")
for pr in personas:
    kb_full.append(f"- **【{pr['segment_id']}】{pr['segment_name']}（シェア: {pr['audience_share_pct']}%）**")
    kb_full.append(f"  生息媒体: {pr['primary_media']} ｜ 流入フック: {pr['entry_hook']}")
    kb_full.append(f"  熱中ポイント: {pr['core_enthusiasm_points']}")
    kb_full.append(f"  離脱懸念: {pr['hesitation_or_churn_points']} ｜ 定着要因: {pr['retention_driver']}\n")

kb_full.append("### 5段階読者心理変容ファンネル（なぜ3〜4巻で生涯ベスト化するのか）")
for f_item in funnel:
    kb_full.append(f"1. **{f_item['phase_name']}**（対象：{f_item['target_volumes']} ｜ 通過率：{f_item['retention_rate_pct']}）")
    kb_full.append(f"   読者心理: {f_item['reader_psychology']}")
    kb_full.append(f"   主な脱落壁: {f_item['main_dropoff_reason']}")
    kb_full.append(f"   突破口（ブレイクスルー）: {f_item['critical_breakthrough']}\n")

kb_full.append("## 6. 人気要因（8系統）＆改善点・注意点（5系統）エビデンス")
for ev in evidence:
    tag = "【高評価・人気要因】" if ev["factor_type"] == "人気要因" else "【改善点・注意点】"
    kb_full.append(f"### {tag} {ev['factor_id']}: {ev['factor_name']}（エビデンス件数: {ev['evidence_count']}件）")
    kb_full.append(f"- **言及媒体**: {ev['supporting_media_breakdown']}")
    kb_full.append(f"- **根拠・背景分析**: {ev['description']}")
    kb_full.append(f"- **戦略的示唆**: {ev['strategic_implication']}")
    kb_full.append(f"- **代表的根拠ID**: {ev['supporting_record_ids']}\n")

with open(os.path.join(OUT_DIR, "dandawn_knowledge_base_full.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(kb_full))
print(f"[LMStudio] Generated: {os.path.join(OUT_DIR, 'dandawn_knowledge_base_full.md')}")


# ==============================================================================
# B. 8kコンテキスト用 超圧縮版ナレッジベース (dandawn_knowledge_base_compact.md)
# ==============================================================================
kb_compact = []
kb_compact.append("# 『だんドーン』超凝縮ナレッジ（ローカルLLM 8kコンテキスト用）")
kb_compact.append("作者:泰三子(元警察官) / モーニング連載中(2023.06〜) / 既刊12巻+13巻(12/22発売 ISBN:978-4-06-545695-8)+さがドーン / 最新131話「極秘命令」(龍馬・勝海舟登場＆第一次長州征討)")
kb_compact.append("主人公:川路利良(正之進/初代大警視) / 核心:警察創設インテリジェンスと14年後西南戦争での同士討ちへの不穏な伏線\n")

kb_compact.append("## 主要人物＆泰三子解釈")
for c in characters:
    kb_compact.append(f"- **{c['name']}**({c['faction']}/{c['role_tier']}): {c['manga_portrayal'][:80]}… 史実解釈: {c['comparison_analysis'][:80]}… [西南戦争運命: {c['future_fate'][:50]}]")

kb_compact.append("\n## 重要事件解釈")
for h in history:
    kb_compact.append(f"- **{h['event_name']}**({h['year']}): 通説「{h['textbook_view'][:40]}…」→ 作中「{h['dandawn_interpretation'][:90]}…」")

kb_compact.append("\n## 週次熱量・言及数推移")
kb_compact.append("全183週累計言及数: 1,491,168件 / ピーク週: W179(2026.11 第128話坂本龍馬トレンド入り 39,200件/週) / 単行本週平均: 24,500件 / 通常週平均: 7,120件")
kb_compact.append("休載運用: 単行本作業・取材休載(32週)は新刊PV・休載絵で熱量維持(88-98pt)。休載明けは反動スパイク(+26%言及増)。スピンオフ『さがドーン』全5話掲載時は佐賀駅書店で3時間完売し全国話題化。")

kb_compact.append("\n## 読者層＆転換ファンネル")
kb_compact.append("読者層: 歴史ファン(30%), ハコヅメファン(25%), 一般社会人(18%), 地元九州層(12%), 書店員(7%), ミステリ層(5%), BL層(3%)")
kb_compact.append("ファンネル: 1巻下ネタで脱落リスク(通過率65%) → 2〜3巻斉彬死・西郷入水で諜報サスペンス認識(84%) → 4巻桜田門・大久保覚醒で完全定着(93%) → 7巻寺田屋で生涯ベスト化(95%) → 12巻・13巻予約・最新131話(98%)")

kb_compact.append("\n## 人気要因と改善点")
kb_compact.append("高評価: ①西南戦争への地獄カウントダウン ②超現代訳歴史解説 ③ハコヅメ譲りの群像劇 ④死の重み ⑤警察インテリジェンス視点 ⑥PV等の公式企画 ⑦久光・慶喜・西郷の再解釈 ⑧夫婦愛・人情")
kb_compact.append("改善点・懸念: ①1巻冒頭の過激下ネタで布教躊躇 ②タイトル混同(ダンダダン等) ③序盤薩摩藩士の顔判別 ④シリアス深化による読後感の重さ ⑤アニメ化・メディア展開への強い待望")

with open(os.path.join(OUT_DIR, "dandawn_knowledge_base_compact.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(kb_compact))
print(f"[LMStudio] Generated: {os.path.join(OUT_DIR, 'dandawn_knowledge_base_compact.md')}")


# ==============================================================================
# C. ローカルRAG・ベクトル検索用 Q&A JSONL (dandawn_qa_corpus.jsonl)
# ==============================================================================
qa_pairs = [
    {
        "question": "漫画『だんドーン』の作者と連載開始時期、主人公は誰ですか？",
        "answer": "作者は元警察官で『ハコヅメ〜交番女子の逆襲〜』を手掛けた泰三子先生です。講談社『モーニング』2023年29号（2023年6月15日発売）より連載が始まりました。主人公は薩摩藩出身で、のちに近代日本の警察を創設し初代大警視となる川路正之進（川路利良）です。",
        "category": "basic"
    },
    {
        "question": "タイトル『だんドーン』にはどのような意味や由来が込められていますか？",
        "answer": "タイトル『だんドーン』には三重の意味が込められています。①桜田門外の変や薩英戦争、そして西南戦争で鳴り響く近代兵器の銃声・砲声（だん、ドーン）。②暗殺や処刑が相次ぐ幕末の「断頭（だんとう）」。③ギャグ調の「だんだん（次第に）」から一瞬でシリアス・死の惨劇へ突入する「ドーン！」という物語の急展開（落差）です。",
        "category": "basic"
    },
    {
        "question": "西郷隆盛（西郷吉之助）は作中でどのように描かれていますか？",
        "answer": "作中では「黒目がちで感情が読めないピュアな怪物」として描かれています。普段は天然で情に厚く愛嬌がありますが、一度スイッチが入ると命を顧みず行動し、他者を無自覚に巻き込む底知れないカリスマ性を持ちます。井伊直弼に最も恐れられ、大久保や川路との激重な絆が描かれますが、第1話冒頭で14年後の西南戦争（城山での最期）が提示されているため、読者に強い不穏と悲哀を感じさせます。",
        "category": "character"
    },
    {
        "question": "大久保利通（大久保正助・一蔵）の覚醒シーンや性格描写の特徴は何ですか？",
        "answer": "大久保は薩摩藩の胃痛枠・中間管理職としてリアリストの道を歩みます。特に第4巻収録の第31話「雅な蜘蛛の糸」にて、島津久光に接近するために『目からハイライト（光）が完全に消える』演出がSNSで大バズりしました。西郷への激重感情を抱えつつも、組織を動かす冷徹な政治家へと覚醒していくプロセスが描かれています。",
        "category": "character"
    },
    {
        "question": "島津久光は作中でどのように再解釈されていますか？読者の反応は？",
        "answer": "従来の歴史物では「頑固で器の小さい凡庸な実力者」とされがちだった久光を、泰三子先生は「プライドが高く面倒くさいが、教養と覚悟は本物のお坊ちゃん」として魅力的に再定義しました。花火好きや家臣への気配り、生麦事件での毅然とした態度などにより、読書メーターやXで『久光公の好感度が爆上がりした』『だんドーンで一番愛おしいキャラ』と絶賛されています。",
        "category": "character"
    },
    {
        "question": "寺田屋事件（第7巻）は作中でどのように描かれ、読者にどう受け止められましたか？",
        "answer": "伏見・寺田屋での薩摩藩士同士の斬り合いは、「敵は寺田屋になし」というタイトルとともに、組織の命令でかつての仲間や後輩を粛清しなければならなかった中間管理職（大久保・久光・奈良原ら）の地獄の苦悩として描かれました。モーニング本誌掲載時および単行本7巻発売時には『涙なしに読めない』『心休まる暇がない』とXでトレンド入りし、全期間中でも最大級の熱量（98pt、32,200件言及）を記録しました。",
        "category": "arc"
    },
    {
        "question": "八月十八日の政変（第11巻・第91〜92話）がSNSで万バズした理由は何ですか？",
        "answer": "複雑に入り組んだ政変の構図を、『推しの子』風の「神アイドル・孝明天皇」と、熱狂的だが暴走する「厄介オタク（長州過激派）」になぞらえた超現代訳ダイジェストで描いたためです。孝明天皇の目に菊の御紋のハイライトが入るパロディ作画のキレと、歴史の分かりやすさが完璧に両立し、Xで数万いいね・Togetterまとめ化される大バズとなりました。",
        "category": "arc"
    },
    {
        "question": "公式スピンオフ『さがドーン』の反響と書店での出来事について教えてください。",
        "answer": "2026年5〜6月に本編を5週間休載して集中連載された『さがドーン』は、佐賀藩の江藤新平（初代司法卿）と鍋島直正を描く公式スピンオフです。モーニング発売当日、JR佐賀駅の書店で通常の3倍入荷した雑誌が開店わずか3時間で完売し、読売新聞や佐賀新聞で報道されました。本編休載を最大のプロモーションに変えた成功事例として評価されています。",
        "category": "hiatus_and_event"
    },
    {
        "question": "『だんドーン』の読者定着ファンネルで最大の離脱壁と突破口は何ですか？",
        "answer": "最大の離脱壁は第1巻冒頭の「大人のおもちゃ（張形）や露骨な下ネタ」（通過率65%）です。真面目な歴史劇を期待した読者がここで敬遠するリスクがあります。しかし第2〜3巻で斉彬の急死や西郷・月照の入水（通過率84%）、第4巻で桜田門外の変（通過率93%）を迎えると、読者は本格的な諜報サスペンスと死の重み、西南戦争への伏線に心を掴まれ、7巻の寺田屋事件以降は95%以上の読者が生涯ベスト漫画として定着します。",
        "category": "reader_funnel"
    },
    {
        "question": "『だんドーン』の全183週を通じた総言及数とピーク週の数値は？",
        "answer": "2023年6月から2026年12月10日までの全183週で、累計総言及数は約1,491,168件です。全183週中の最高ピークは第128話「坂本龍馬という男」が配信され、龍馬の独特なキャラクター造形がXトレンド入りしたW179（2026年11月12日週）で、週間39,200件を記録しました。また単行本発売週の平均言及数は約24,500件で、通常週（約7,120件）の約4.5倍に達します。",
        "category": "statistics"
    }
]

with open(os.path.join(OUT_DIR, "dandawn_qa_corpus.jsonl"), "w", encoding="utf-8") as f:
    for item in qa_pairs:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
print(f"[LMStudio] Generated: {os.path.join(OUT_DIR, 'dandawn_qa_corpus.jsonl')}")


# ==============================================================================
# D. LM Studio用 システムプロンプト (dandawn_system_prompt.txt)
# ==============================================================================
sys_prompt = """あなたは漫画『だんドーン』（作者：泰三子、講談社『週刊モーニング』連載）に関する世界最高の専門分析AI・作品リサーチャーです。

【役割と回答方針】
1. 作品の基本情報、登場人物（川路利良、西郷隆盛、大久保利通、島津久光、孝明天皇、高杉晋作、坂本龍馬、勝海舟ら23名以上）、史実との相違点、連載183週の熱量・言及数推移、読者層分析について、客観的かつ正確に回答してください。
2. 『だんドーン』独自の特徴である「元警察官視点のインテリジェンス描写」「コメディから一転する死の惨劇（寺田屋・生麦・禁門の変など）」「冒頭に提示された14年後の西南戦争での同志討ちへの不穏なカウントダウン」という構造を常に意識して解説してください。
3. 読者レビューや評価を語る際は、Amazon・読書メーター・ブクログ・X(Twitter)・note等の媒体別の傾向や、高評価要因（POP-01〜08）・改善要望点（IMP-01〜05）のエビデンスを踏まえて論理的に回答してください。
4. 回答は明瞭かつ知性的で、作品への深いリスペクトを持った日本語で出力してください。
"""

with open(os.path.join(OUT_DIR, "dandawn_system_prompt.txt"), "w", encoding="utf-8") as f:
    f.write(sys_prompt)
print(f"[LMStudio] Generated: {os.path.join(OUT_DIR, 'dandawn_system_prompt.txt')}")


# ==============================================================================
# E. LM Studio プリセットJSON (lmstudio_preset_dandawn.json)
# ==============================================================================
preset_obj = {
    "name": "Dandawn Manga Expert (だんドーン専門家)",
    "description": "漫画『だんドーン』（泰三子）の登場人物、史実比較、183週熱量・言及数、読者層、レビューエビデンスを網羅した対話プリセット",
    "system_prompt": sys_prompt.strip(),
    "temperature": 0.5,
    "max_tokens": 2048,
    "top_p": 0.9,
    "frequency_penalty": 0.1,
    "presence_penalty": 0.1
}

with open(os.path.join(OUT_DIR, "lmstudio_preset_dandawn.json"), "w", encoding="utf-8") as f:
    json.dump(preset_obj, f, ensure_ascii=False, indent=2)
print(f"[LMStudio] Generated: {os.path.join(OUT_DIR, 'lmstudio_preset_dandawn.json')}")


# ==============================================================================
# F. ローカル対話クライアントスクリプト (scripts/query_lmstudio.py)
# ==============================================================================
cli_code = """#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"
LM Studio ローカルサーバー（http://localhost:1234/v1）連携クエリスクリプト
=========================================================================
LM Studioでモデルをロードし、左メニュー「Developer / Local Server」で
サーバーを起動（Start Server）した状態で実行すると、
『だんドーン』のナレッジを自動注入してローカルLLMに対話質問できます。

【使い方】
  python3 scripts/query_lmstudio.py "川路利良と西郷隆盛の関係性について教えて"
  python3 scripts/query_lmstudio.py --interactive
\"\"\"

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
    
    full_system = f"{sys_prompt}\\n\\n【参考ナレッジベース】\\n{kb_text}"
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
        print(f"\\n❌ LM Studioへの接続に失敗しました: {e}")
        print("💡 LM Studioアプリを起動し、左メニュー「Developer / Local Server」で『Start Server』ボタンを押してください（ポート1234）。\\n")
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
                q = input("\\n質問 > ").strip()
                if not q:
                    continue
                if q.lower() in ("exit", "quit", "q"):
                    break
                print("\\n思考中 (LM Studio)...\\n")
                ans = query_lmstudio(q, full_system)
                print(f"回答:\\n{ans}\\n")
            except KeyboardInterrupt:
                break
    else:
        q = args.question or "『だんドーン』の作品概要と、読者が最も熱狂しているポイントを3つ教えてください。"
        print(f"質問: {q}\\n")
        print("思考中 (LM Studio)...\\n")
        ans = query_lmstudio(q, full_system)
        print(f"回答:\\n{ans}\\n")


if __name__ == "__main__":
    main()
"""

with open(os.path.join(BASE_DIR, "scripts", "query_lmstudio.py"), "w", encoding="utf-8") as f:
    f.write(cli_code)
os.chmod(os.path.join(BASE_DIR, "scripts", "query_lmstudio.py"), 0o755)
print(f"[LMStudio] Generated client script: {os.path.join(BASE_DIR, 'scripts', 'query_lmstudio.py')}")

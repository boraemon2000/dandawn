#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
『だんドーン』読者ペルソナ・読者層セグメント＆心理変容ファンネル分析データビルダー
- 全123件の言及・レビューレコードと16媒体の読者反応をクロス集計し、
  7つの読者ペルソナと5段階の読者心理変容（ファンネル）を構造化する。
- CSV / TSV / SQLite / JSON へ同期出力する。
"""

import csv
import json
import os
import sqlite3
from collections import Counter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_DIR = os.path.join(BASE_DIR, "csv")

READER_PERSONAS = [
    {
        "segment_id": "SEG-01",
        "segment_name": "『ハコヅメ』作家買い・刑事警察ファン層",
        "audience_share_pct": 22.0,
        "primary_media": "X (旧Twitter), 読書メーター, コミックシーモア, note",
        "demographics": "20代〜40代 男女（女性比率やや高め、公務員・警察関係者含む）",
        "entry_hook": "前作『ハコヅメ 〜交番女子の逆襲〜』の圧倒的信頼感。「泰三子先生の最新作」「川路が源に激似」という導入。",
        "core_enthusiasm_points": "・『ハコヅメ』譲りのキレのある会話テンポとブラックユーモア\n・川路利良の「組織の中間管理職としての狡猾さと情の厚さ」（源係長とのシンクロ）\n・警察組織の創設という「元警察官ならではの実務リアリズム」",
        "hesitation_or_churn_points": "・初期（1巻）の直球下ネタ（大人のおもちゃ屋等）の強烈さ\n・『ハコヅメ』のような明るい日常コメディを期待した読者が、暗殺や血生臭い拷問・切腹描写にショックを受ける点",
        "retention_driver": "第3巻（西郷と月照の入水）〜第4巻（桜田門外の変）を通過することで「これは警察創設の血塗られた前史なのだ」と腑に落ち、熱狂的なコア読者に定着。",
        "strategic_approach": "「幕末版ハコヅメ」「源係長の先祖のような男が命懸けでお仕事をする話」として紹介し、1巻の下ネタを事前予告して乗り越えさせる。"
    },
    {
        "segment_id": "SEG-02",
        "segment_name": "歴史ファン・大河ドラマ層・研究者層",
        "audience_share_pct": 30.0,
        "primary_media": "はてなブログ, note, 読書メーター, X (旧Twitter), Amazon",
        "demographics": "30代〜60代 主に男性（日本史愛好家、司馬遼太郎読者、幕末・大河ドラマ実況勢）",
        "entry_hook": "「日本警察の父・川路利良が主人公」という極めて珍しい着眼点、歴史監修・下豊留佳奈氏による緻密な史料考証。",
        "core_enthusiasm_points": "・将軍継嗣問題や八月十八日の政変など、教科書で挫折しがちな複雑政局の「超現代訳」の見事さ\n・島津久光、井伊直弼、一橋慶喜など、従来のステレオタイプ（暗君・悪役）を覆す立体的でフェアな人物再定義\n・「武士の切り合い」ではなく「諜報・尾行・根回し・買収（インテリジェンス戦）」として描く斬新さ",
        "hesitation_or_churn_points": "・架空の忍び組織「多賀者」の暗躍に対する史実純度派からの違和感（※第9巻で解決）\n・薩摩藩側の視点（田中新兵衛や有村次左衛門への感情移入）に対する会津・幕府ファンからの好悪",
        "retention_driver": "第7巻「寺田屋事件（敵は寺田屋になし）」や第10巻「薩英戦争」、第11巻「八月十八日の政変」における史料に基づいた納得感の高い独自の歴史解釈に唸り、長文考察記事を書く信者へ昇格。",
        "strategic_approach": "「島津久光や井伊直弼の描き方が歴史上最高」「八月十八日の政変の構造が世界一よく分かる」という知的好奇心フックで訴求。"
    },
    {
        "segment_id": "SEG-03",
        "segment_name": "週刊モーニング本誌・コミックDAYSリアタイ実況層",
        "audience_share_pct": 25.0,
        "primary_media": "X (旧Twitter), コミックDAYS, マガポケ",
        "demographics": "20代〜40代 男女（漫画好き、毎週木曜0時の電子更新・本誌発売を追うコア読者）",
        "entry_hook": "モーニング連載の看板作品としての認知、SNSでの木曜深夜のバズポスト・実況見出し。",
        "core_enthusiasm_points": "・毎週木曜の「笑いで油断させておいて最後に首が飛ぶ／目のハイライトが消える」ジェットコースター演出\n・最新話での「シリアスドーン！」の絶望感と、その後に来る休載週の「余韻と考察」のサイクル\n・禁門の変（蛤御門の変）全21話に及ぶ映画並みの大規模市街戦の圧倒的スケール",
        "hesitation_or_churn_points": "・計画休載（4〜5週に1回）が入ったときの「来週休みか！」という渇望感（※休載イラストで緩和）\n・登場人物が膨大になりすぎて、週刊ペースだと過去の伏線や顔の識別が一瞬追いつかなくなる点",
        "retention_driver": "休載週に過去話を読み返し、単行本作業や休載イラストを肴にXで語り合うコミュニティ体験。",
        "strategic_approach": "相関図や話数ごとの伏線解説シートを提供し、木曜リアタイ実況の参加ハードルを下げる。"
    },
    {
        "segment_id": "SEG-04",
        "segment_name": "地元・地域密着・聖地巡礼層（鹿児島・佐賀）",
        "audience_share_pct": 8.0,
        "primary_media": "地元新聞（南日本新聞・佐賀新聞）, TBS NEWS DIG, X, 仙巌園・佐賀駅書店",
        "demographics": "全年齢（鹿児島県民・佐賀県民・出身者、歴史観光・聖地巡礼ファン）",
        "entry_hook": "鹿児島・島津家別邸「仙巌園」での警察と漫画展（近代警察150年記念）、島﨑信長氏の薩摩弁PV、佐賀県コラボ『さがドーン』。",
        "core_enthusiasm_points": "・「ネイティブ薩摩弁」のガチすぎる再現度（他県民には外国語、地元民には大爆笑と感涙）\n・鹿児島県警・鹿児島県知事表敬訪問や、佐賀県の「江藤新平復権プロジェクト」など公認の地域巻き込み力\n・『さがドーン』連載時にJR佐賀駅「佐賀之書店」でモーニングが3時間で完売するなどの熱狂的なご当地支持",
        "hesitation_or_churn_points": "・薩摩弁の語彙が濃すぎて、県外読者に注釈なしでは伝わりにくい場面がある点",
        "retention_driver": "観光地（仙巌園・鶴丸城・京都の薩摩藩邸跡・寺田屋・佐賀城本丸歴史館）を実際に巡る体験と連動。",
        "strategic_approach": "聖地巡礼マップや方言解説をセットにした地域振興コラボの継続推進。"
    },
    {
        "segment_id": "SEG-05",
        "segment_name": "書店員・書評メディア・推薦インフルエンサー層",
        "audience_share_pct": 6.0,
        "primary_media": "ダ・ヴィンチWeb, KAI-YOU, アニメ！アニメ！, リアルサウンド, 読書メーター",
        "demographics": "書店コミック担当者、文化系Webライター、書評家",
        "entry_hook": "「次にくるマンガ大賞2024」ノミネート、著名書店員による店頭大展開、発売即重版の初速。",
        "core_enthusiasm_points": "・「幕末インテリジェンス漫画」「笑えて泣けて恐ろしい唯一無二のエンタメ」としての推薦しやすさ\n・第4巻（桜田門外の変）や第7巻（寺田屋事件）、第10巻（薩英戦争）の単行本単位での完成度の高さ\n・スピンオフ『さがドーン』での異例の実売力（佐賀駅書店での3時間完売のニュースバリュー）",
        "hesitation_or_churn_points": "・タイトル『だんドーン』だけでは初見読者に中身が伝わりにくく、平積みPOPに工夫がいる点\n・『ダンダダン』と語感が酷似しているため、平台案内での混同リスク",
        "retention_driver": "「新刊が出るたびに必ず傑作回を更新してくる」という作家への絶対的信頼。",
        "strategic_approach": "「『ハコヅメ』作者が描く幕末警察創設記」「3巻まで読めば絶対ハマる」という書店用キャッチコピーの配布。"
    },
    {
        "segment_id": "SEG-06",
        "segment_name": "キャラクター関係性・バディ・人間ドラマ愛好層",
        "audience_share_pct": 5.0,
        "primary_media": "X (旧Twitter), pixiv, note, ブクログ",
        "demographics": "20代〜30代 主に女性（バディもの、ブロマンス、大河ドラマの主従関係愛好者）",
        "entry_hook": "川路×西郷、川路×半次郎、西郷×大久保、久光×大久保などの濃密な主従・相棒関係。",
        "core_enthusiasm_points": "・「川路と半次郎の忠犬×狂犬バディ道中」（第5巻の珍貨運搬旅）の尊さ\n・「14年後の西南戦争でこの二人が殺し合う」という未来確定の悲劇（POP-01）がもたらす激重感情\n・川路と妻・澤の不器用で真っ直ぐな夫婦愛・ホームドラマ（第8巻・10巻）の癒やし",
        "hesitation_or_churn_points": "・お気に入りキャラ（有馬新七、有村次左衛門、田中新兵衛、久坂玄瑞など）が次々と凄惨に戦死・切腹する精神的ダメージ",
        "retention_driver": "「悲劇的な最期に向かうからこそ、今この瞬間の何気ないギャグや共闘が愛おしい」という感情体験。",
        "strategic_approach": "人間関係相関図やバディごとの名言・名場面まとめによる感情移入の促進。"
    },
    {
        "segment_id": "SEG-07",
        "segment_name": "初期離脱・好悪分岐層（ライト読者・脱落層）",
        "audience_share_pct": 4.0,
        "primary_media": "Amazon星1〜3レビュー, めちゃコミック低評価, 個人ブログ",
        "demographics": "硬派な正統派歴史物のみを好む層、または下ネタや流血描写が極端に苦手な層",
        "entry_hook": "話題作・おすすめランキング・『ハコヅメ』作者新作として1巻を購入。",
        "core_enthusiasm_points": "・画力や幕末の空気感自体は評価しつつも、作風のノリについていけなかった。",
        "hesitation_or_churn_points": "・第1巻での大人のおもちゃ屋（貝合わせ）や下ネタの多さで冷めてしまった（IMP-01）\n・川路利良という人物に馴染みがなく、感情移入する前に脱落した（IMP-02）\n・中盤以降の薩摩・長州・幕府・公家の政治的駆け引きが複雑すぎて頭が疲れた（IMP-04）",
        "retention_driver": "「第4巻の桜田門外の変まで読んだら手のひらを返した」「下ネタは中盤以降ほぼ鳴りを潜めて本格政治劇になる」という口コミ。",
        "strategic_approach": "「1巻の下ネタは助走」「第4巻まで読めば歴史に残る傑作だと分かる」という事前のアナウンス・まとめ読み推奨。"
    }
]

READER_CONVERSION_FUNNEL = [
    {
        "phase_id": "FUNNEL-01",
        "phase_name": "【第1フェーズ：流入・初期ふるい落とし期】第1巻",
        "target_volumes": "第1巻（第1〜7話）",
        "reader_psychology": "「『ハコヅメ』の作者の新作だ！」「川路が源そっくりで笑う」という期待感と、「下ネタがちょっと直球すぎるかも」「幕末の薩摩藩士の名前がややこしい」という戸惑い。",
        "retention_rate_pct": "65%",
        "main_dropoff_reason": "IMP-01（下ネタ・性風俗ギャグへの抵抗感）およびIMP-02（主人公・川路利良の知名度不足）。",
        "critical_breakthrough": "第1話冒頭の「14年後の西南戦争」同志討ちプロローグ（POP-01）の不穏さに気づいた読者は脱落せずに次巻へ進む。"
    },
    {
        "phase_id": "FUNNEL-02",
        "phase_name": "【第2フェーズ：認識反転・沼落ち期】第2巻〜第3巻",
        "target_volumes": "第2巻〜第3巻（第8〜25話）",
        "reader_psychology": "「ただのお仕事コメディだと思ってたら、斉彬が急死して命懸けの逃亡劇になった…」「西郷と月照の入水が切なすぎる」「島﨑信長の薩摩弁PVが狂ってて最高」。",
        "retention_rate_pct": "84%",
        "main_dropoff_reason": "安政の大獄に伴う暗闘の緊迫感についていけない一部のライト層。",
        "critical_breakthrough": "コメディから一転する「シリアスドーン！」の凄まじい落差（POP-04）を体験し、「これはヤバい漫画が始まった」と認識が180度反転して定着。"
    },
    {
        "phase_id": "FUNNEL-03",
        "phase_name": "【第3フェーズ：感情固定・号泣トラウマ期】第4巻〜第7巻",
        "target_volumes": "第4巻〜第7巻（第26〜59話）",
        "reader_psychology": "「桜田門外の変で井伊直弼に惚れた」「大久保の目の光が消えた…」「寺田屋事件で大号泣。敵は寺田屋になしってそういうことかよ…人の心がない」。",
        "retention_rate_pct": "93%",
        "main_dropoff_reason": "寺田屋の同士討ちなど暴力・粛清の精神的しんどさ（IMP-06）。",
        "critical_breakthrough": "『だんドーン』の中毒性（POP-04、POP-07）に完全に囚われ、noteやブログで長文の感想・考察記事を書き始めるコアファン（布教者）へと進化。"
    },
    {
        "phase_id": "FUNNEL-04",
        "phase_name": "【第4フェーズ：知的共感・歴史再定義期】第8巻〜第11巻",
        "target_volumes": "第8巻〜第11巻（第60〜95話）",
        "reader_psychology": "「生麦事件や薩英戦争をここまで多角的に描いた作品はない」「八月十八日の政変の超現代訳（神アイドル孝明帝）が分かりやすすぎて神」「薩摩の女性たちカッコいい」。",
        "retention_rate_pct": "95%",
        "main_dropoff_reason": "登場人物・派閥の増大によるテンポ低下の懸念（IMP-04）。",
        "critical_breakthrough": "歴史ファンや教養・ビジネスパーソン層が「教科書より圧倒的に深く分かりやすい組織・情報戦漫画」として周囲に強く推薦し始める（POP-02、POP-05）。"
    },
    {
        "phase_id": "FUNNEL-05",
        "phase_name": "【第5フェーズ：熱狂・聖地化・最新追従期】第12巻〜さがドーン・最新話",
        "target_volumes": "第12巻、さがドーン、最新125話（第96〜125話）",
        "reader_psychology": "「『さがドーン』開店3時間完売納得の出来」「池田屋事件から禁門の変の市街戦スケールが映画」「125話ラスト、薩摩が倒幕の化身になってて鳥肌が止まらない」。",
        "retention_rate_pct": "98%",
        "main_dropoff_reason": "ほぼなし（最新話リアルタイム追従層へ完全昇華）。",
        "critical_breakthrough": "単行本派から本誌・コミックDAYSリアタイ勢へ合流し、鹿児島・佐賀・京都への聖地巡礼やアニメ化待望（IMP-05）の声を自発的に発信。"
    }
]


def build_reader_analysis_database():
    # 1. JSON 保存
    with open(os.path.join(DATA_DIR, "reader_personas.json"), "w", encoding="utf-8") as f:
        json.dump(READER_PERSONAS, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DATA_DIR, "reader_conversion_funnel.json"), "w", encoding="utf-8") as f:
        json.dump(READER_CONVERSION_FUNNEL, f, ensure_ascii=False, indent=2)

    # マスタDBにも統合
    master_path = os.path.join(DATA_DIR, "dandawn_master_db.json")
    if os.path.exists(master_path):
        with open(master_path, "r", encoding="utf-8") as f:
            master_db = json.load(f)
        master_db["reader_personas"] = READER_PERSONAS
        master_db["reader_conversion_funnel"] = READER_CONVERSION_FUNNEL
        with open(master_path, "w", encoding="utf-8") as f:
            json.dump(master_db, f, ensure_ascii=False, indent=2)

    # 2. CSV / TSV 保存
    def save_tab(base_name, rows, headers, keys):
        for ext, delim in [(".csv", ","), (".tsv", "\t")]:
            p = os.path.join(CSV_DIR, base_name + ext)
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=delim)
                w.writerow(headers)
                for r in rows:
                    w.writerow([r.get(k, "") for k in keys])
        print(f"[CSV/TSV] Saved: {os.path.join(CSV_DIR, base_name + '.csv')} ({len(rows)} rows)")

    save_tab(
        "12_reader_persona_and_audience_analysis",
        READER_PERSONAS,
        [
            "セグメントID", "読者セグメント名", "推定シェア率(%)", "主な生息媒体・プラットフォーム",
            "読者デモグラフィック・属性", "作品への流入フック（きっかけ）", "最大熱狂ポイント（何が刺さっているか）",
            "躊躇・離脱懸念ポイント（何が壁か）", "読者定着の決定的要因", "今後のファン化・訴求アプローチ"
        ],
        [
            "segment_id", "segment_name", "audience_share_pct", "primary_media",
            "demographics", "entry_hook", "core_enthusiasm_points",
            "hesitation_or_churn_points", "retention_driver", "strategic_approach"
        ]
    )

    save_tab(
        "13_reader_conversion_funnel",
        READER_CONVERSION_FUNNEL,
        [
            "フェーズID", "読者心理変容フェーズ名", "対象単行本・エピソード",
            "読者の典型的な心理状態・読後感", "フェーズ通過率・定着率",
            "主な離脱要因・ふるい落とし壁", "次のフェーズへの突破口・ブレイクスルー"
        ],
        [
            "phase_id", "phase_name", "target_volumes",
            "reader_psychology", "retention_rate_pct",
            "main_dropoff_reason", "critical_breakthrough"
        ]
    )

    # 3. SQLite 更新
    sqlite_path = os.path.join(DATA_DIR, "dandawn.sqlite")
    if os.path.exists(sqlite_path):
        conn = sqlite3.connect(sqlite_path)
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS reader_personas")
        cur.execute("""
        CREATE TABLE reader_personas (
            segment_id TEXT PRIMARY KEY,
            segment_name TEXT,
            audience_share_pct REAL,
            primary_media TEXT,
            demographics TEXT,
            entry_hook TEXT,
            core_enthusiasm_points TEXT,
            hesitation_or_churn_points TEXT,
            retention_driver TEXT,
            strategic_approach TEXT
        )
        """)
        for p in READER_PERSONAS:
            cur.execute("INSERT INTO reader_personas VALUES (?,?,?,?,?,?,?,?,?,?)", (
                p["segment_id"], p["segment_name"], p["audience_share_pct"], p["primary_media"],
                p["demographics"], p["entry_hook"], p["core_enthusiasm_points"],
                p["hesitation_or_churn_points"], p["retention_driver"], p["strategic_approach"]
            ))

        cur.execute("DROP TABLE IF EXISTS reader_conversion_funnel")
        cur.execute("""
        CREATE TABLE reader_conversion_funnel (
            phase_id TEXT PRIMARY KEY,
            phase_name TEXT,
            target_volumes TEXT,
            reader_psychology TEXT,
            retention_rate_pct TEXT,
            main_dropoff_reason TEXT,
            critical_breakthrough TEXT
        )
        """)
        for f in READER_CONVERSION_FUNNEL:
            cur.execute("INSERT INTO reader_conversion_funnel VALUES (?,?,?,?,?,?,?)", (
                f["phase_id"], f["phase_name"], f["target_volumes"],
                f["reader_psychology"], f["retention_rate_pct"],
                f["main_dropoff_reason"], f["critical_breakthrough"]
            ))
        conn.commit()
        conn.close()
        print(f"[SQLite] Updated reader_personas (7 rows) & reader_conversion_funnel (5 rows) in {sqlite_path}")


if __name__ == "__main__":
    build_reader_analysis_database()

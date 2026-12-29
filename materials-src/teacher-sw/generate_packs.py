#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《老友記數碼學堂》14軟件 導師手冊 + 義工陪學包 生成器（WeasyPrint, A4大字）。
內容來源：../content_*.py（LESSONS）+ content_specific.py（專屬卡位/講稿）。
用法：python3 generate_packs.py [all|canva|...] [--zips]
"""
import os, sys, html, importlib, zipfile
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))  # materials-src（content_*.py）
from content_specific import META, DEMO, STUCK, ENCOURAGE
from weasyprint import HTML

BASE = os.environ.get("LOKLING_V3_BASE") or os.path.expanduser("~/workspace/goals/goal-14/files/樂齡數碼學堂-軟件課程")
MASCOT = os.path.join(os.path.dirname(HERE), "brand", "mascot-tablet-circle.jpg")
MASCOT_VOL = os.path.join(os.path.dirname(HERE), "brand", "mascot-thumb-circle.jpg")
e = html.escape

CSS = """
@page { size: A4; margin: 12mm 14mm 16mm 14mm; background: #FFF8EC;
  @bottom-left { content: string(doctitle); font-family:"Noto Sans CJK HK"; font-size:10pt; color:#5A6B67; }
  @bottom-right { content: "第 " counter(page) " 頁"; font-family:"Noto Sans CJK HK"; font-size:10pt; color:#5A6B67; } }
@page cover { margin: 0; background: #0B4F4A; @bottom-left{content:none} @bottom-right{content:none} }
* { box-sizing: border-box; }
body { font-family:"Noto Sans CJK HK","Noto Sans TC",sans-serif; color:#173F3A; font-size:13pt; line-height:1.45; margin:0; }
.cover { page: cover; position:relative; height:296mm; background:linear-gradient(160deg,#0B4F4A 0%,#0E6B62 62%,#12806F 100%);
  color:#FFF8EC; padding:22mm 18mm 16mm; page-break-after:always; }
.cover .badge { display:inline-block; background:#E8A33D; color:#173F3A; font-weight:bold; font-size:14pt;
  border-radius:999px; padding:5px 18px; }
.cover .kicker { color:#E8A33D; font-weight:bold; font-size:16pt; margin-top:16mm; letter-spacing:2px; }
.cover h1 { font-size:40pt; line-height:1.25; margin:6px 0 8px; color:#fff; }
.cover .sw { font-size:27pt; font-weight:bold; color:#FFD98A; margin:4px 0 10px; }
.cover .intro { font-size:15.5pt; line-height:1.65; color:#FFF3D9; }
.cover .lessons { background:rgba(255,248,236,.13); border:1.5px solid rgba(232,163,61,.75);
  border-radius:12px; padding:14px 20px; margin-top:12mm; }
.cover .lessons div { font-size:14.5pt; margin:7px 0; }
.cover .lessons b { color:#E8A33D; }
.cover .foot { margin-top:12mm; font-size:13pt; color:#D9EDE8; line-height:1.6; }
.cover img.mascot { position:absolute; right:16mm; top:18mm; width:40mm; height:40mm; border-radius:50%; }
.cover .tagline { color:#E8A33D; font-weight:bold; font-size:16pt; margin-top:10px; }
.doctitle { string-set: doctitle content(); display:none; }
h2 { color:#0B4F4A; font-size:18pt; margin:13px 0 6px; border-left:8px solid #E8A33D; padding-left:12px; page-break-after:avoid; }
h3 { color:#0E6B62; font-size:15pt; margin:10px 0 4px; page-break-after:avoid; }
p { margin:0 0 7px; }
ul { list-style:none; padding:0; margin:0 0 6px; }
li { margin-bottom:3px; }
.mark { color:#0E6B62; font-weight:bold; margin-right:9px; }
.mark.amber { color:#C47F17; }
.card { background:#fff; border:1.5px solid #E5DCC8; border-radius:12px; padding:10px 15px; margin:8px 0; page-break-inside:avoid; }
.warn { background:#FFF1D6; border:1.8px solid #E8A33D; border-radius:12px; padding:9px 15px; margin:8px 0; page-break-inside:avoid; }
.danger { background:#FDECEC; border:2px solid #C0392B; border-radius:12px; padding:9px 15px; margin:8px 0; page-break-inside:avoid; }
.tip { background:#E3F2EF; border:1.5px solid #0E6B62; border-radius:12px; padding:9px 15px; margin:8px 0; page-break-inside:avoid; }
table { width:100%; border-collapse:collapse; background:#fff; margin:8px 0 12px; font-size:13pt; }
th { background:#0E6B62; color:#fff; text-align:left; padding:6px 9px; font-size:13pt; }
td { border-bottom:1px solid #E5DCC8; padding:5px 9px; vertical-align:top; }
tr { page-break-inside:avoid; }
.lesson-head { background:#0B4F4A; color:#fff; border-radius:12px; padding:11px 18px; margin:0 0 8px; page-break-inside:avoid; }
.lesson-head .no { color:#E8A33D; font-weight:bold; font-size:14pt; }
.lesson-head .t { font-size:20pt; font-weight:bold; line-height:1.3; margin:2px 0; }
.lesson-head .s { color:#FFF3D9; font-size:13.5pt; }
.newpage { page-break-before:always; }
.quote { font-size:14.5pt; }
.small-note { color:#5A6B67; font-size:12pt; }
.fill td { height:22px; }
.center { text-align:center; }
.chk { font-size:15pt; }
"""

def lis(items, mark="●", cls=""):
    return "<ul>" + "".join(f'<li><span class="mark {cls}">{mark}</span>{e(t)}</li>' for t in items) + "</ul>"

def cover(sw, kind, intro, lessons, audience_line):
    ls = "".join(f"<div><b>第{L['num']}堂</b>　{e(L['title'])}</div>" for L in lessons)
    mascot = MASCOT if kind == "導師手冊" else MASCOT_VOL
    return f"""<div class="cover">
<img class="mascot" src="file://{mascot}"/>
<div class="badge">老友記數碼學堂</div>
<div class="kicker">{e(kind)}</div>
<h1>{e(sw)}</h1>
<div class="sw">四堂課程{'教案與評估' if kind=='導師手冊' else '一對一陪學包'}</div>
<p class="intro">{e(intro)}</p>
<div class="tagline">樂樂老師陪你慢慢學，唔使驚</div>
<div class="lessons">{ls}</div>
<p class="foot">{e(audience_line)}<br>一步一件事，陪學員自己做到。</p>
</div>"""

def lesson_time_table(L, prev):
    steps = [t for t, _ in L["steps"]]
    first = "、".join(steps[:4]); second = "、".join(steps[4:])
    warm = (f"重溫上一堂「{prev['recap'][0]}」，問回家小任務做成點" if prev
            else "迎接學員、講今日目標同安全守則，檢查裝置電量同字體大細")
    rows = [
        ("0–5 分鐘", "迎接重溫", warm),
        ("5–12 分鐘", "概念講解", L["concept_title"] + "：" + L["concept"][0]),
        ("12–27 分鐘", "示範＋跟做（一）", f"導師示範「{first}」，每步停低俾學員跟做"),
        ("27–45 分鐘", "小休＋示範（二）", f"先小休望遠、巡視處理卡位；再示範「{second}」，學員完成成個流程"),
        ("45–55 分鐘", "課堂練習", "三項練習逐項做（見答案要點），互相欣賞成品"),
        ("55–60 分鐘", "重溫收尾", "讀重點重溫、講回家小任務、提醒安全"),
    ]
    trs = "".join(f"<tr><td>{e(a)}</td><td><b>{e(b)}</b></td><td>{e(c)}</td></tr>" for a, b, c in rows)
    return f"<table><tr><th style='width:24mm'>時間</th><th style='width:34mm'>環節</th><th>內容</th></tr>{trs}</table>"

def manual_html(meta, lessons):
    sid, sw, mod, accent, intro, grad, focus = meta
    parts = [f'<div class="doctitle">老友記數碼學堂｜{e(sw)} 導師手冊</div>',
             cover(sw, "導師手冊", intro, lessons, "對象：導師。每堂約60分鐘，教案、卡位處理、練習答案同評估準則齊備。")]
    # 總覽
    rows = "".join(
        f"<tr><td><b>第{L['num']}堂</b></td><td><b>{e(L['title'])}</b></td>"
        f"<td>{e(L['objectives'][2])}</td></tr>" for L in lessons)
    parts.append(f"""<h2>單元總覽</h2>
<p>{e(intro)}共4堂、每堂約60分鐘，60歲以上零基礎都跟到。導師示範同陪做，<b>唔代辦帳戶、唔代入密碼或驗證碼、唔掂學員金錢、唔影學員證件</b>；學員自己撳、自己決定，先至學得識又安心。</p>
<table><tr><th style='width:18mm'>堂數</th><th style='width:64mm'>主題</th><th>完成標誌</th></tr>{rows}</table>
<h3>教學原則（四堂通用）</h3>
{lis(["大字慢講、一步一件事：每步示範完停低，學員跟做完先下一步；用筆記編號講「而家做第幾步」。",
      f"本單元最要睇住：{focus}。巡視時優先幫卡喺呢啲位嘅學員。",
      "唔代做、唔收集個人資料：唔搶學員部機，練習用日常相／假想例子，唔影證件、唔記密碼。",
      "畫面以官方最新版本為準；按鈕位置唔同就教「搵邊個字」，唔好死記位置。"])}
<h3>課前準備清單</h3>
<p>☐ 投影字體放大到最後排睇到，備充電線　☐ 學員筆記＋評估表印好，筆、放大鏡備用<br>
☐ 示範用帳戶登入好（唔用學員帳戶示範）　☐ 檢查網絡，預備用筆記示意圖離線講概念<br>
☐ 義工坐學員旁邊一對一陪學</p>
<div class="tip"><b>節奏提示：</b>跟唔上就刪示範次數、保練習時間；寧願做熟三步，唔好趕晒八步冇人做到。完成標誌做到先算合格。</div>""")
    # 每堂教案
    for i, L in enumerate(lessons):
        prev = lessons[i-1] if i else None
        stuck_rows = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in STUCK[sw][i])
        flow = [f"開場講完成標誌：{L['objectives'][2]}",
                f"概念：{L['concept_title']}——{L['concept'][0]}",
                "示範跟做：" + " → ".join(t for t, _ in L["steps"]) + "（每步示範一次、跟做一次）",
                f"練習後收尾：讀重點重溫（{'；'.join(L['recap'])}）；回家小任務：{L['homework']}"]
        answers = [f"練習{j+1}「{p}」→ 合格要點：{L['recap'][j % len(L['recap'])]}"
                   for j, p in enumerate(L["practice"])]
        faq = f"<b>常見問：{e(L['faq'][0][0])}</b> 答：{e(L['faq'][0][1])}"
        parts.append(f"""<div class="newpage"></div>
<div class="lesson-head"><div class="no">第{L['num']}堂教案（約60分鐘）</div>
<div class="t">{e(L['title'])}</div><div class="s">{e(L['subtitle'])}</div></div>
<p><b>學習目標：</b>{'；'.join(e(o) for o in L['objectives'])}</p>
<h3>時間分配表</h3>{lesson_time_table(L, prev)}
<h3>教學流程</h3>{lis(flow, "▸")}
<h3>示範講稿重點</h3>
<div class="card"><p class="quote">{e(DEMO[sw][i])}</p>
<p>逐字講出撳緊邊度、點解咁撳，停低問「跟唔跟到？」安全句大聲講一次：<b>{e(L['safety'][0])}</b></p></div>
<h3>學員常見卡位同處理</h3>
<table><tr><th style='width:62mm'>卡位</th><th>處理方法</th></tr>{stuck_rows}</table>
<h3>課堂練習答案要點（自己做到＋做完檢查，唔追求靚）</h3>{lis(answers, "✓")}
<p>{faq}</p>
<div class="warn"><b>⚠ 安全提醒（收尾讀一次）：</b>{'；'.join(e(x) for x in L['safety'])}</div>""")
    # 評估表
    eval_rows = ""
    for L in lessons:
        for j, o in enumerate(L["objectives"]):
            eval_rows += (f"<tr><td>第{L['num']}堂</td><td>{e(o)}</td>"
                          f"<td class='center chk'>☐</td><td class='center chk'>☐</td><td class='center chk'>☐</td><td></td></tr>")
    parts.append(f"""<div class="newpage"></div><h2>評估表（可列印）</h2>
<p>學員稱呼／編號：＿＿＿＿＿＿＿＿　導師：＿＿＿＿＿＿＿＿　日期：＿＿＿＿＿＿＿＿</p>
<p class="small-note">只寫稱呼或編號，唔好寫身份證號碼、電話等個人資料。每項評估勾一格：未做到／要提點先做到／自己做到。</p>
<table><tr><th style='width:18mm'>堂數</th><th>評估項目</th><th style='width:20mm'>未做到</th><th style='width:22mm'>要提點</th><th style='width:22mm'>自己做到</th><th style='width:30mm'>備註</th></tr>{eval_rows}</table>
<p>整體評語／下次跟進：＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿</p>
<h2>結業準則</h2>
{lis([f"出席：4堂入面最少出席3堂；缺席嗰堂要用義工陪學包補做練習先計完成。",
      f"結業任務：{grad}",
      "安全紅線（必須全中）：講得出唔俾密碼驗證碼、唔俾人代辦帳戶、唔亂撳不明連結；本單元安全重點逐堂讀過一次。",
      "評估表12項入面，最少9項「自己做到」、其餘「要提點」都可以結業；有「未做到」就安排一對一重溫嗰一堂，唔好勉強俾合格。",
      "結業記錄只記稱呼／編號同完成日期，唔收集證件號碼等個人資料；證書唔好印學員私人資料。"])}
<div class="tip"><b>未達標跟進：</b>唔好講「唔合格」，講「我哋再陪你練多一次呢一堂」。用義工陪學包步驟卡逐堂補做，補完再評估一次就得。</div>
<p class="small-note">本手冊為教育用途，軟件畫面、功能同安排以官方最新公布為準。唔好將密碼、驗證碼、身份證號碼俾任何人，包括自稱職員嘅人。懷疑受騙可致電防騙易熱線18222，緊急打999。</p>""")
    return "".join(parts)

def volunteer_html(meta, lessons):
    sid, sw, mod, accent, intro, grad, focus = meta
    parts = [f'<div class="doctitle">老友記數碼學堂｜{e(sw)} 義工陪學包</div>',
             cover(sw, "義工陪學包", intro, lessons, "對象：義工。一對一陪學員慢慢做，唔代做、唔代入密碼，陪佢自己做到。")]
    parts.append(f"""<h2>陪學點用呢包</h2>
<p>你嘅角色係<b>陪</b>，唔係代做。學員自己撳、自己決定，你負責講清楚一步、等佢做完、讚佢做到。本單元最要睇住：<b>{e(focus)}</b>。</p>
{lis(["坐學員旁邊，同一方向睇畫面；唔好搶佢部機，手指指住位置講就得。",
      "一次講一步，做完先講下一步；佢跟唔上就停低重講，唔好越講越快。",
      "讚具體做啱嘅地方，唔好講「咁簡單都唔識」；錯咗講「唔緊要，我哋返轉頭再試」。",
      "遇到密碼、驗證碼、俾錢、證件畫面即刻停，叫學員自己處理或搵導師。"])}
<h3>課前檢查</h3>
{lis(["☐ 學員裝置叉夠電、字體調到佢睇得舒服、音量適中",
      "☐ 學員筆記同本陪學包步驟卡放喺手邊，筆備用",
      "☐ 知道今日係第幾堂、完成標誌係乜；唔肯定先問導師",
      "☐ 座位光線充足，唔反光；預備休息，唔好連續做太耐"])}""")
    # 步驟卡
    for i, L in enumerate(lessons):
        steps = "".join(f"<li><span class='mark'>{j+1}.</span><b>{e(t)}</b>——{e(d.split('，')[0].split('；')[0])}</li>"
                        for j, (t, d) in enumerate(L["steps"]))
        stuck = lis([f"{a} → {b}" for a, b in STUCK[sw][i][:2]], "⚠", "amber")
        parts.append(f"""<div class="card"><h3 style="margin-top:0">步驟卡・第{L['num']}堂：{e(L['title'])}</h3>
<p><b>今日完成標誌：</b>{e(L['objectives'][2])}</p>
<p><b>陪做步驟（一步一停）：</b></p><ul>{steps}</ul>
<p><b>睇住呢啲位：</b></p>{stuck}
<p><b>鼓勵一句：</b>{e(ENCOURAGE[sw][i % 2])}</p>
<p><b>練習完成先打勾：</b>☐ 練習1　☐ 練習2　☐ 練習3（題目見學員筆記「課堂練習」）</p></div>""")
    parts.append(f"""<h2>陪學檢查清單</h2>
<table><tr><th style='width:30mm'>時候</th><th>檢查事項</th></tr>
<tr><td><b>開始前</b></td><td>☐ 裝置電量同字體　☐ 今日目標講清楚　☐ 安全守則讀一次</td></tr>
<tr><td><b>陪做中</b></td><td>☐ 一步一停　☐ 學員自己撳　☐ 卡位即停低重講　☐ 適時休息望遠</td></tr>
<tr><td><b>練習時</b></td><td>☐ 三項練習逐項做　☐ 做完檢查成品　☐ 讚具體做啱嘅地方</td></tr>
<tr><td><b>完結前</b></td><td>☐ 重溫重點　☐ 回家小任務講清楚　☐ 填進度記錄表　☐ 有問題交俾導師跟進</td></tr></table>
<h2>鼓勵說話範例</h2>
{lis(ENCOURAGE[sw] + ["「慢慢嚟，唔使急，我陪你做完呢一步先。」",
      "「你頭先自己搵到嗰個掣，記性好好。」",
      "「撳錯唔緊要，返轉頭再試就得，部機唔會壞。」",
      "「今日做到呢度已經好叻，下次我哋再練熟啲。」"], "♥", "amber")}
<div class="warn"><b>唔好咁講：</b>「咁簡單都唔識」「快啲啦，人哋做完喇」「俾我幫你撳晒佢」。代做一次，學員就少一次自己做到嘅機會。</div>
<h2>安全界線（必須遵守）</h2>
<div class="danger">{lis([
      "唔代入密碼／驗證碼：學員自己輸入，你擰開面唔好睇，更加唔好記低。",
      "唔代辦帳戶：唔幫學員開戶、登記、綁卡或改設定入面嘅帳戶資料。",
      "唔掂學員金錢：唔代增值、唔代轉帳、唔代俾錢，唔好經手現金或銀行卡。",
      "唔影學員證件：身份證、銀行卡、醫療文件一律唔影、唔抄、唔記錄。",
      "唔收集個人資料：記錄表只寫稱呼／編號，唔寫電話、地址、證件號碼。",
      "見到可疑訊息、催俾錢、叫俾驗證碼，即刻停低搵導師；懷疑受騙打18222，緊急打999。"], "✕")}
<p><b>本單元特別留意：</b>{e(lessons[0]['safety'][0])} {e(lessons[3]['safety'][0])}</p></div>""")
    # 進度記錄表
    rows = ""
    for L in lessons:
        rows += (f"<tr><td><b>第{L['num']}堂</b><br>{e(L['title'])}</td><td></td>"
                 f"<td>☐ 練習1　☐ 練習2　☐ 練習3<br>☐ 自己做到　☐ 要提點　☐ 未做到</td>"
                 f"<td></td><td></td></tr>")
    parts.append(f"""<div class="newpage"></div><h2>學員進度記錄表（可列印）</h2>
<p>學員稱呼／編號：＿＿＿＿＿＿＿＿　義工：＿＿＿＿＿＿＿＿　導師：＿＿＿＿＿＿＿＿</p>
<p class="small-note">只寫稱呼或編號，唔好寫身份證號碼、電話、地址等個人資料。</p>
<table class="fill"><tr><th style='width:38mm'>堂數</th><th style='width:20mm'>日期</th><th style='width:46mm'>完成情況</th><th style='width:40mm'>卡位／需要提點</th><th style='width:28mm'>下次跟進</th></tr>{rows}</table>
<h3>結業任務查核</h3>
<p>☐ {e(grad)}</p>
<p>☐ 安全紅線講得出：唔俾密碼驗證碼、唔俾人代辦帳戶、唔亂撳不明連結</p>
<p>整體評語：＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿</p>
<p class="small-note">軟件畫面以官方最新版本為準；密碼、驗證碼、身份證號碼唔好俾任何人。</p>""")
    return "".join(parts)

def build(meta):
    sid, sw, modname, accent, intro, grad, focus = meta
    lessons = importlib.import_module(modname).LESSONS
    outdir = os.path.join(BASE, sw); os.makedirs(outdir, exist_ok=True)
    made = []
    for kind, body in [("導師手冊", manual_html(meta, lessons)), ("義工陪學包", volunteer_html(meta, lessons))]:
        doc = (f'<!DOCTYPE html><html lang="zh-Hant-HK"><head><meta charset="utf-8">'
               f"<title>{e(sw)} {kind}</title><meta name=\"author\" content=\"老友記數碼學堂\"><style>{CSS}</style></head><body>{body}</body></html>")
        out = os.path.join(outdir, f"{sw}-{kind}.pdf")
        HTML(string=doc).write_pdf(out)
        made.append(out); print("made", out, flush=True)
    return made

BATCHES = [(META[0:4], "第一批-Canva-豆包-剪映-美圖秀秀-16堂教材.zip"),
           (META[4:9], "第二批-港話通-DeepSeek-微信-Google相簿-防騙視伏App-20堂教材.zip"),
           (META[9:14], "第三批-YouTube-智方便醫健通-八達通AlipayHK-即夢AI-Zoom-20堂教材.zip")]

def zip_dir(zf, sw):
    d = os.path.join(BASE, sw)
    for fn in sorted(os.listdir(d)):
        zf.write(os.path.join(d, fn), f"{sw}/{fn}")

def rebuild_zips():
    for meta in META:
        sid, sw = meta[0], meta[1]
        for name in [f"{sw}-4堂教材.zip", f"lok-ling-{sid}-4-lessons.zip"]:
            with zipfile.ZipFile(os.path.join(BASE, name), "w", zipfile.ZIP_DEFLATED) as zf:
                zip_dir(zf, sw)
            print("zip", name, flush=True)
    for metas, name in BATCHES:
        with zipfile.ZipFile(os.path.join(BASE, name), "w", zipfile.ZIP_DEFLATED) as zf:
            for meta in metas: zip_dir(zf, meta[1])
        print("zip", name, flush=True)
    with zipfile.ZipFile(os.path.join(BASE, "老友記數碼學堂-14軟件56堂全套教材.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for meta in META: zip_dir(zf, meta[1])
    print("zip 全套", flush=True)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    targets = META if (not args or args[0] == "all") else [m for m in META if m[0] in args or m[1] in args]
    for meta in targets: build(meta)
    if "--zips" in sys.argv: rebuild_zips()
    print("DONE", len(targets))

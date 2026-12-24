#!/usr/bin/env python3
"""老友記數碼學堂每週自動檢查（只用標準庫）。

檢查：網站健康、免費課程官方連結同截止日、友智識支援點官方數據、
公眾假期快照、教材 Release 資產。輸出 Markdown 報告；
有待覆核項目 exit 2，全部正常 exit 0，腳本錯誤 exit 1。
唔改課程內容；假期快照差異只喺報告提示（更新經 PR 人手覆核）。
"""
import argparse, hashlib, json, sys, urllib.request, urllib.error
from datetime import date, datetime, timezone, timedelta

HKT = timezone(timedelta(hours=8))
UA = {"User-Agent": "lok-ling-weekly-check/1.0 (+https://matthewksc1219.github.io/lok-ling-digital-academy/)"}
SUPPORT_URL = "https://www.digitalpolicy.gov.hk/open_data/smart_silver_di_programme_for_elders/smart-silver-digital-inclusion-programme-for-elders.json"
HOLIDAY_API = "https://www.1823.gov.hk/common/ical/tc.json"
RELEASES_API = "https://api.github.com/repos/matthewksc1219/lok-ling-digital-academy/releases?per_page=20"

issues, oks = [], []

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()

def check_url(label, url):
    try:
        status, body = fetch(url)
        if status == 200 and len(body) > 0:
            oks.append(f"{label}：正常（HTTP 200，{len(body)} bytes）")
            return body
        issues.append(f"{label}：HTTP {status} 或內容為空 — {url}")
    except Exception as e:
        issues.append(f"{label}：連唔到（{e}）— {url}")
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--report", default="weekly-report.md")
    ap.add_argument("--site", default="https://matthewksc1219.github.io/lok-ling-digital-academy/")
    a = ap.parse_args()
    today = datetime.now(HKT).date()

    # 1 網站健康
    body = check_url("網站首頁", a.site)
    if body and "老友記數碼學堂".encode() not in body and "樂齡數碼學堂".encode() not in body:
        issues.append("網站首頁：搵唔到學堂名稱，內容可能異常")
    for f in ["courses.json", "support-points.json", "govdata.json", "manifest.json", "sw.js"]:
        check_url(f"站內檔案 {f}", a.site.rstrip("/") + "/" + f)

    # 2 免費課程：官方連結 + 截止日 + 核實日期
    try:
        data = json.load(open(f"{a.root}/courses.json", encoding="utf-8"))
        for c in data.get("courses", []):
            name = f"免費課程「{c.get('name','?')}」"
            if c.get("url"):
                check_url(name + " 官方連結", c["url"])
            dl = c.get("deadline")
            if dl:
                try:
                    d = datetime.fromisoformat(dl).date()
                    if d < today:
                        oks.append(f"{name}：已截止（{d}），網站應標示已截止")
                except ValueError:
                    issues.append(f"{name}：截止日期格式異常 {dl}")
            v = c.get("verified")
            if v and (today - date.fromisoformat(v)).days > 90:
                issues.append(f"{name}：超過 90 日未核實（{v}），請人手覆核")
    except FileNotFoundError:
        issues.append("courses.json 唔見咗")

    # 3 支援點官方數據 vs 快照
    try:
        snap = json.load(open(f"{a.root}/support-points.json", encoding="utf-8"))
        n_snap = len(snap.get("points", []))
        raw = check_url("友智識支援點官方數據", SUPPORT_URL)
        if raw:
            try:
                live = json.loads(raw)
                if isinstance(live, dict) and "Programme" in live:
                    items = [loc for org in live["Programme"].get("Organisations", [])
                             for loc in org.get("HelpdeskLocations", [])]
                else:
                    items = live if isinstance(live, list) else live.get("points") or live.get("data") or []
                if items and len(items) != n_snap:
                    issues.append(f"支援點數量有變：快照 {n_snap} 個，官方現時 {len(items)} 個，請覆核後更新快照")
                elif items:
                    oks.append(f"支援點數量同快照一致（{n_snap} 個）")
            except Exception as e:
                issues.append(f"支援點官方數據解析失敗：{e}")
        sd = snap.get("snapshot")
        if sd and (today - date.fromisoformat(sd)).days > 90:
            issues.append(f"支援點快照超過 90 日（{sd}），請更新")
    except FileNotFoundError:
        issues.append("support-points.json 唔見咗")

    # 4 公眾假期快照
    try:
        gov = json.load(open(f"{a.root}/govdata.json", encoding="utf-8"))
        hol = gov.get("holidays", [])
        years = sorted({h["d"][:4] for h in hol})
        future = [h for h in hol if h["d"] >= today.strftime("%Y%m%d")]
        if not future:
            issues.append("公眾假期快照已全部過期，請更新 govdata.json")
        else:
            oks.append(f"公眾假期快照涵蓋 {years}，未來假期 {len(future)} 日")
        raw = check_url("1823 公眾假期數據", HOLIDAY_API)
        if raw:
            try:
                live = json.loads(raw)
                events = live.get("vcalendar", [{}])[0].get("vevent", []) if isinstance(live, dict) else []
                if events:
                    oks.append(f"1823 假期數據可讀（{len(events)} 項）")
            except Exception as e:
                issues.append(f"1823 假期數據解析失敗：{e}")
    except FileNotFoundError:
        issues.append("govdata.json 唔見咗")

    # 5 教材 Release 資產
    raw = check_url("教材 Release 清單", RELEASES_API)
    if raw:
        try:
            rels = json.loads(raw)
            if not rels:
                issues.append("未有任何教材 Release")
            for rel in rels:
                assets = rel.get("assets", [])
                empty = [x["name"] for x in assets if not x.get("size")]
                if empty:
                    issues.append(f"Release {rel.get('tag_name')} 有空檔案：{', '.join(empty)}")
                else:
                    oks.append(f"Release {rel.get('tag_name')}：{len(assets)} 個資產，大小正常")
        except Exception as e:
            issues.append(f"Release 清單解析失敗：{e}")

    lines = [f"# 老友記數碼學堂每週檢查報告 {today.isoformat()}", ""]
    if issues:
        lines += [f"## ⚠ 待覆核（{len(issues)} 項）", ""] + [f"- {i}" for i in issues] + [""]
    else:
        lines += ["## ✅ 全部正常，冇待覆核項目", ""]
    lines += ["## 正常項目", ""] + [f"- {o}" for o in oks] + ["",
              "---", "由 scripts/weekly_check.py 自動產生。課程內容唔會被自動改寫；待覆核項目請人手確認。"]
    open(a.report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"issues={len(issues)} ok={len(oks)} report={a.report}")
    return 2 if issues else 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"weekly_check error: {e}", file=sys.stderr)
        sys.exit(1)

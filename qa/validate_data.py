"""declarations.json 무결성 점검 (수집·갱신 후 실행)

python3 qa/validate_data.py
"""
import json, sys, collections, re

import os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(HERE, "data", "declarations.json")
CATS = {"university", "school", "legal", "civic", "media", "foreign", "intlorg"}
REGIONS = {"서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "경기", "강원",
           "충북", "충남", "전북", "전남", "경북", "경남", "제주", "전국", "해외"}

d = json.load(open(PATH, encoding="utf-8"))
items = d["items"]
errs, warns = [], []

ids = collections.Counter(i["id"] for i in items)
for k, v in ids.items():
    if v > 1:
        errs.append(f"중복 id: {k}")

for it in items:
    tag = it.get("id", "?")
    if it.get("category") not in CATS:
        errs.append(f"{tag}: 잘못된 category {it.get('category')}")
    if it.get("region") not in REGIONS:
        errs.append(f"{tag}: 잘못된 region {it.get('region')}")
    src = it.get("source") or {}
    if not src.get("url", "").startswith("http"):
        errs.append(f"{tag}: 출처 URL 없음")
    if not src.get("outlet"):
        errs.append(f"{tag}: 출처 언론사 없음")
    if not it.get("summary"):
        errs.append(f"{tag}: 요지 없음")
    dt = it.get("date")
    if dt and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dt):
        errs.append(f"{tag}: 날짜 형식 오류 {dt}")
    if dt is None:
        warns.append(f"{tag}: 발표일 미확인")

# 집계 일관성
counts = collections.Counter(i["category"] for i in items)
print("카테고리:", dict(counts), "· 총", len(items), "건")
print("지역:", dict(collections.Counter(i["region"] for i in items)))

trend = d.get("trend", {}).get("university_series", [])
vals = [t["universities"] for t in trend]
if vals != sorted(vals):
    errs.append("누적 대학 수가 단조 증가가 아닙니다")

print("\n경고", len(warns), "건 (발표일 미확인)")
for w in warns:
    print("  -", w)
print("\n오류", len(errs), "건")
for e in errs:
    print("  ✗", e)
sys.exit(1 if errs else 0)

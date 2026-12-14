"""declarations.json 확충 스크립트
- 대학: 대학시국선언지도(campus-declaration-map-2026, 2026-12-15 00:00 기준) 원자료에서
  '탄핵소추 비판과 우려' 입장 선언만 골라 대학별 항목으로 병합한다.
- 법조: 공개 보도로 확인한 성명·판사회의 항목을 추가한다.
python3 data-src/build_items.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "declarations.json")
CAMPUS = os.path.join(HERE, "data-src", "campus_data.json")
AGG = "대학시국선언지도"
AGG_URL = "https://desinger-leejunwon.github.io/campus-declaration-map-2026/"
AGG_ASOF = "2026-12-15 00:00"

d = json.load(open(DATA, encoding="utf-8"))
c = json.load(open(CAMPUS, encoding="utf-8"))
items = d["items"]
UU, FU, Ss = c["UU"], c["FU"], c["Ss"]

# ---------- helpers ----------
def josa(word, with_batchim, without_batchim):
    """마지막 한글 음절의 받침 유무로 조사를 고른다. 따옴표·괄호는 건너뛴다."""
    cleaned = word.strip().strip("'\"'’”)]»")
    for ch in reversed(cleaned):
        if "가" <= ch <= "힣":
            return with_batchim if (ord(ch) - 0xAC00) % 28 else without_batchim
    return without_batchim


def norm(s):
    s = re.sub(r"\(.*?\)", "", s)
    return s.replace(" ", "").replace("국립", "")


def stance(s):
    return s[10] if len(s) >= 11 else 0


existing_ids = {i["id"] for i in items}
existing_univ = {}
for i in items:
    if i["category"] == "university":
        existing_univ.setdefault(norm(i["name"]), i)

aliases = {}
for row in FU:
    aliases.setdefault(row[0], [norm(a) for a in row[1]])

added_univ, merged_univ, skipped = [], 0, []

for key, meta in UU.items():
    name, region = meta["n"], meta["g"]
    recs = [s for s in Ss if key in s[0] and stance(s) == 0]
    if not recs:
        continue
    cand = [norm(name)] + aliases.get(name, [])
    if any(x in existing_univ for x in cand):
        merged_univ += 1
        continue
    # 대표 선언: 총학생회·중앙운영위 우선, 없으면 주체 순서대로, 그다음 이른 날짜
    recs.sort(key=lambda s: (s[2], s[8]))
    p = recs[0]
    issuer, cat, typ, title, desc = p[1], p[2], (p[3] or ""), p[5], p[6]
    if not typ:
        typ = {0: "시국선언", 1: "성명", 2: "성명", 3: "시국선언", 4: "시국선언", 5: "공동 시국선언"}.get(cat, "시국선언")
    subject = f"{issuer}{josa(issuer, '은', '는')} "
    what = (f"「{title}」 " if title else "") + f"{typ}{josa(typ, '을', '를')}"
    if not desc:
        summary = subject + what + " 발표하며 대법원장 탄핵소추에 대한 비판과 우려를 밝혔다."
    else:
        desc = desc.rstrip()
        if not desc.endswith((".", "다", "음", "함", "됨")):
            desc = desc + "."
        summary = subject + what + " 발표했다. " + desc
    if len(recs) > 1:
        summary += f" 이 대학에서 확인된 비판·우려 표명은 모두 {len(recs)}건이다."

    outlet = url = None
    for rec in [p] + [r for r in recs if r is not p]:
        for s0 in (rec[7] or []):
            if isinstance(s0, (list, tuple)) and len(s0) == 2 and str(s0[1]).startswith("http"):
                outlet, url = s0[0], s0[1]
                break
        if url:
            break
    if url:
        stitle = f"{typ} 게시물(발표 원문)" if outlet == "인스타그램" else typ
    else:
        outlet, url, stitle = AGG, AGG_URL, name
    dt = p[8][:10]

    item = {
        "id": f"u-{key}",
        "name": name,
        "category": "university",
        "issuer": issuer,
        "type": typ,
        "region": region,
        "date": dt,
        "summary": summary,
        "note": f"집계: {AGG}({AGG_ASOF}) · 확인된 비판·우려 선언 {len(recs)}건",
        "source": {"outlet": outlet, "title": stitle, "date": dt, "url": url},
    }
    if item["id"] in existing_ids:
        item["id"] = f"u-{key}-2"
    items.append(item)
    existing_ids.add(item["id"])
    added_univ.append(item)

# ---------- 법조 ----------
FN = "https://www.fnnews.com/news/202611251901525384"
FN2 = "https://www.fnnews.com/news/202612021058269338"
FN3 = "https://www.fnnews.com/news/202612141923366492"
MUNHWA = "https://www.munhwa.com/article/11635727"
HANI = "https://www.hani.co.kr/arti/society/society_general/1291504.html"
YNA = "https://www.yna.co.kr/view/AKR20261210075700004"
CHOSUN = "https://www.chosun.com/national/court_law/2026/12/14/6MSEKMRIJBEV7GMGAO5X5D3SDI/"

legal = [
    dict(id="l-seoulbar-1125", name="서울지방변호사회 (탄핵 추진 단계 성명)",
         issuer="서울지방변호사회", type="성명", region="서울", date="2026-11-25",
         summary="조희대 대법원장 탄핵소추 추진에 대해 “사법권 독립의 관점에서 깊은 우려를 표한다”고 밝혔다. 탄핵이 정치적 책임을 추궁하거나 국가기관 사이의 견해 차이를 해소하는 수단으로 쓰여서는 안 된다고 지적하고, 법원의 재판 결과를 탄핵소추 근거로 삼는 선례가 생기면 법관의 독립적 판단이 위축되고 사법제도 전반에 대한 신뢰가 훼손될 수 있다고 우려했다.",
         quote="사법권의 독립은 사법부의 권위를 지키거나 법관의 신분을 보호하기 위한 특권이 아니라, 국민 누구나 정치적·사회적 압력에 흔들리지 않는 공정한 재판을 받을 수 있도록 보장하는 헌법적 장치",
         source=dict(outlet="파이낸셜뉴스", title="대법원장 탄핵 추진에 변호사단체 잇단 우려…“사법권 독립 훼손”(종합)", date="2026-11-25", url=FN)),
    dict(id="l-busanbar-1125", name="부산지방변호사회",
         issuer="부산지방변호사회", type="성명", region="부산", date="2026-11-25",
         summary="‘조작기소 특검법’ 국회 통과와 대법원장 탄핵 시도에 대한 성명을 내고, 국회 다수당의 사법부 수반에 대한 탄핵소추 시도가 정치적 목적을 위해 권한을 남용하는 것이라는 의심을 거둘 수 없다고 비판했다. 탄핵제도의 목적에 부합하는 신중하고 합리적인 권한 행사를 국회에 촉구했다.",
         quote="국회 다수당의 사법부 수반에 대한 탄핵소추 시도가 정치적 목적을 위해 권한을 남용하는 것이라는 의심을 거둘 수 없다",
         source=dict(outlet="파이낸셜뉴스", title="대법원장 탄핵 추진에 변호사단체 잇단 우려…“사법권 독립 훼손”(종합)", date="2026-11-25", url=FN)),
    dict(id="l-hanbyun-1126", name="한반도 인권과 통일을 위한 변호사모임 (한변)",
         issuer="한반도 인권과 통일을 위한 변호사모임", type="성명", region="전국", date="2026-11-26",
         summary="“정략적인 이유로 대법원장을 탄핵하겠다는 것이 국헌문란”이라고 비판했다. 다수 대법관이 참여한 전원합의체 결론을 두고 대법원장 한 사람에게 책임을 묻는 것은 재판의 심리·판결 과정에 대한 무지는 차치하고 책임주의 원칙에서도 벗어난 발상이라고 지적했다.",
         source=dict(outlet="파이낸셜뉴스", title="“조희대 탄핵 중단하라” “재판 독립 위협”…국내외 변호사 단체 잇단 성명", date="2026-12-02", url=FN2)),
    dict(id="l-j13-1201", name="사법연수원 13기 법조인",
         issuer="사법연수원 13기 법조인 82명", type="성명", region="전국", date="2026-12-01",
         summary="사법연수원 13기 법조인 82명이 성명을 내고 “탄핵은 사법부를 정치권력에 예속시키려는 위험한 발상”이라고 비판했다.",
         source=dict(outlet="문화일보", title="曺탄핵 반대성명 확산… “與 사법부 무력화 목적 의구심”", date="2026-12-02", url=MUNHWA)),
    dict(id="l-j5-1210", name="사법연수원 5기 동기 법조인",
         issuer="사법연수원 5기 동기 35명 (박일환 전 대법관·이동흡 전 헌법재판관·김종빈 전 검찰총장 등)",
         type="성명", region="전국", date="2026-12-10",
         summary="사법연수원 5기 동기 35명이 성명을 내고 “견제하라고 준 권한으로 다른 헌법기관을 마비시키는 것은 탄핵소추권의 남용이요, 권력분립의 파괴”라며 “사법부를 짓밟는 탄핵은 헌정 파괴”라고 비판했다. 더 바랄 자리도 이익도 없는 이들이 다시 나선 것은 재판 독립을 보장한 헌법 제103조가 짓밟히는 현실을 두고 볼 수 없기 때문이라고 밝혔다.",
         quote="견제하라고 준 권한으로 다른 헌법기관을 마비시키는 것은 탄핵소추권의 남용이요, 권력분립의 파괴",
         source=dict(outlet="한겨레", title="윤석열 탄핵소추 변호사도 “조희대 탄핵, 위헌 사유 안 보여”", date="2026-12-10", url=HANI)),
    dict(id="l-senior159-1210", name="법조계 원로·법조인 159명",
         issuer="임채진 전 검찰총장·김현 전 대한변호사협회장 등 법조인 159명",
         type="공동성명", region="전국", date="2026-12-10",
         summary="“탄핵은 마음에 들지 않는 판결을 벌하는 도구가 아니다”, “판결을 사유로 대법원장을 탄핵한다면 전국의 모든 판사에게 ‘다음은 너’라고 경고하는 것과 같다”고 비판하고 더불어민주당에 탄핵소추안 철회를 촉구했다. 민주당이 제시한 6가지 소추 사유를 조목조목 반박하며, 각각으로는 탄핵 사유가 되지 못하는 일을 여럿 모은다고 탄핵 사유가 되지 않고 어느 것도 헌법위반의 중대성이 인정되지 않는다고 주장했다.",
         quote="탄핵은 마음에 들지 않는 판결을 벌하는 도구가 아니다",
         source=dict(outlet="연합뉴스", title="임채진·김현 등 159명 “마음에 안 드는 판결 했다고 탄핵하나”", date="2026-12-10", url=YNA)),
    dict(id="l-kimjinhwan-1210", name="김진한 변호사 (개인 입장)",
         issuer="김진한 변호사 (윤석열 전 대통령 탄핵심판 국회 측 대리인단 실무 총괄)",
         type="개인 입장", region="전국", date="2026-12-10",
         summary="페이스북을 통해 대법원장 탄핵소추에 반대한다는 입장을 밝혔다. 대법관 제청에 관한 결정은 헌법위반이라는 판단을 유지하면서도 “대법원장의 탄핵을 정당화할 만큼 중대한 위법·위헌 사유는 보이지 않는다”고 지적하고, 조 대법원장에게도 파국을 막기 위한 마지막 노력을 촉구했다.",
         quote="대법원장의 탄핵을 정당화할 만큼 중대한 위법·위헌 사유는 보이지 않는다",
         source=dict(outlet="한겨레", title="윤석열 탄핵소추 변호사도 “조희대 탄핵, 위헌 사유 안 보여”", date="2026-12-10", url=HANI)),
    dict(id="l-gwangjufam-1211", name="광주가정법원 전체판사회의",
         issuer="광주가정법원 법관 8명 전원", type="판사회의", region="광주", date="2026-12-11",
         summary="전체판사회의를 열고 소속 법관 8명 전원이 “대법원장에 대한 탄핵소추 의결로 개별 법관의 재판상 독립이 위축될 우려를 낳은 현 상황에 깊은 유감을 표명한다”는 의견을 의결했다. 탄핵소추안 가결 이후 법원 내 첫 공식 유감 표명이었다.",
         quote="대법원장에 대한 탄핵소추 의결로 개별 법관의 재판상 독립이 위축될 우려를 낳은 현 상황에 깊은 유감을 표명한다",
         source=dict(outlet="조선일보", title="오늘부터 전국 22개 법원서 판사회의… 변호사 830명은 시국선언", date="2026-12-14", url=CHOSUN)),
    dict(id="l-seoulhigh-1214", name="서울고등법원 전체판사회의",
         issuer="서울고법 전체판사회의 (법관 122명 표결, 찬성 121·반대 1)", type="판사회의", region="서울", date="2026-12-14",
         summary="전체판사회의를 열고 “헌정사상 초유의 대법원장 탄핵소추와 직무 정지라는 엄중한 상황에 대해 깊은 우려와 유감을 표명한다”는 결의안을 통과시켰다. “재판의 독립은 민주주의와 법치주의를 지탱하는 근간이고, 이를 위협하는 시도는 결코 용인될 수 없다”고 밝혔다.",
         quote="재판의 독립은 민주주의와 법치주의를 지탱하는 근간이고, 이를 위협하는 시도는 결코 용인될 수 없다",
         source=dict(outlet="파이낸셜뉴스", title="“曺 탄핵소추 단호히 반대”…각급 법원 판사회의서 우려·유감 잇따라", date="2026-12-14", url=FN3)),
    dict(id="l-seoulfam-1214", name="서울가정법원 전체판사회의",
         issuer="서울가정법원 전체판사회의", type="판사회의", region="서울", date="2026-12-14",
         summary="“사법권의 독립은 국민의 기본권 보장과 헌법 질서 수호를 위한 근간”이라며 “사법권의 독립을 침해하는 대법원장 탄핵에 단호히 반대한다”고 밝혔다.",
         quote="사법권의 독립을 침해하는 대법원장 탄핵에 단호히 반대한다",
         source=dict(outlet="파이낸셜뉴스", title="“曺 탄핵소추 단호히 반대”…각급 법원 판사회의서 우려·유감 잇따라", date="2026-12-14", url=FN3)),
    dict(id="l-seoulbukbu-1214", name="서울북부지방법원 부장판사회의",
         issuer="서울북부지법 부장판사회의", type="판사회의", region="서울", date="2026-12-14",
         summary="부장판사회의를 열고 사법의 독립과 재판의 독립은 법관 개인의 특권이 아니라 국민 모두가 공정하게 재판받을 권리를 보장하기 위한 최후의 안전장치라며, 입법부의 탄핵소추권도 사법 독립을 보장하는 헌법 질서 안에서 신중하게 행사돼야 한다고 밝혔다. 그럼에도 특정 재판의 결과 등을 계기로 한 대법원장 탄핵소추에 대해 깊은 유감을 표명했다.",
         source=dict(outlet="파이낸셜뉴스", title="“曺 탄핵소추 단호히 반대”…각급 법원 판사회의서 우려·유감 잇따라", date="2026-12-14", url=FN3)),
    dict(id="l-daeguhigh-1214", name="대구고등법원 전체판사회의",
         issuer="대구고법 법관 전체판사회의", type="판사회의", region="대구", date="2026-12-14",
         summary="“사법 및 재판 독립은 어떠한 권력으로부터도 영향을 받지 않는 공정한 재판을 받을 국민의 기본권을 보장하기 위한 헌법원리”라며 “사법 및 재판 독립이 위협받는 현재의 상황을 심각하게 받아들이고, 대법원장 탄핵소추 의결에 대해 깊은 우려를 표한다”고 밝혔다.",
         quote="대법원장 탄핵소추 의결에 대해 깊은 우려를 표한다",
         source=dict(outlet="파이낸셜뉴스", title="“曺 탄핵소추 단호히 반대”…각급 법원 판사회의서 우려·유감 잇따라", date="2026-12-14", url=FN3)),
    dict(id="l-daegudist-1214", name="대구지방법원 전체판사회의",
         issuer="대구지법 전체판사회의", type="판사회의", region="대구", date="2026-12-14",
         summary="“헌정사상 유례없는 대법원장 탄핵소추와 직무 정지라는 엄중한 상황을 마주한 데 대하여 깊은 유감을 표명한다”는 입장을 냈다. 앞서 8일 부장판사회의에서는 “정치적 이유로 탄핵 제도를 남용하는 것을 반대한다”고 결의했다.",
         quote="헌정사상 유례없는 대법원장 탄핵소추와 직무 정지라는 엄중한 상황을 마주한 데 대하여 깊은 유감을 표명한다",
         source=dict(outlet="파이낸셜뉴스", title="“曺 탄핵소추 단호히 반대”…각급 법원 판사회의서 우려·유감 잇따라", date="2026-12-14", url=FN3)),
]

added_legal = []
ORDER = ["id", "name", "category", "issuer", "type", "region", "date", "summary", "quote", "note", "source"]
for row in legal:
    if row["id"] in existing_ids:
        continue
    row["category"] = "legal"
    row = {k: row[k] for k in ORDER if k in row}
    items.append(row)
    existing_ids.add(row["id"])
    added_legal.append(row)

# ---------- meta / 집계 갱신 ----------
d["meta"]["as_of"] = "2026-12-15T00:30:00+09:00"
d["meta"]["as_of_label"] = "2026년 12월 15일 00:30 기준"
d["meta"]["scope"] = (
    "공개 보도와 공식 성명을 기준으로, 조희대 대법원장 탄핵소추에 대한 반대·비판·우려 입장을 정리한 기록 아카이브입니다. "
    "탄핵에 찬성하는 입장은 수록하지 않았으며, 이 때문에 전체 여론의 분포를 보여주는 자료가 아닙니다. "
    "각 항목에는 발표 주체·일자·요지와 출처를 함께 표기했고, 확인되지 않은 내용은 넣지 않았습니다. "
    "대학 항목은 대학시국선언지도(campus-declaration-map-2026)가 2026-12-15 00:00에 공개한 집계 중 "
    "'탄핵소추 비판과 우려'로 분류된 선언만 골라 대학별로 정리했고, 집계에 없는 대학은 언론 보도로 확인된 것만 넣었습니다."
)
d["regions"]["aggregate"] = {
    "label": "전국 대학 시국선언 집계(참고)",
    "as_of": AGG_ASOF,
    "note": "집계 사이트가 공개한 ‘선언 확인 대학’ 수로, 찬반 입장을 구분하지 않은 값입니다. 이 아카이브가 수록한 대학(비판·우려 표명)과 기준이 다릅니다.",
    "source": {"outlet": AGG, "title": "대학시국선언지도 — 2026", "date": "2026-12-15", "url": AGG_URL},
    "counts": {"서울": 38, "인천": 2, "경기": 23, "강원": 3, "충북": 3, "충남": 7, "세종": 0,
               "대전": 7, "전북": 4, "광주": 2, "전남": 2, "대구": 4, "경북": 12, "울산": 3,
               "부산": 11, "경남": 4, "제주": 2},
    "total_universities": 127,
    "total_declarations": 254,
}

json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open(DATA, "a", encoding="utf-8").write("\n")

import collections
print("추가 대학", len(added_univ), "· 기존 병합", merged_univ)
print("추가 법조", len(added_legal))
print("카테고리", dict(collections.Counter(i["category"] for i in items)), "총", len(items))

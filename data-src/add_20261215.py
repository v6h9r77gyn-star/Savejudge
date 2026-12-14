# -*- coding: utf-8 -*-
"""2026-12-15 01:00 라운드 — 자료 보강 패치

- 새 항목 23건 추가 (법조·시민단체·고교·언론·외신)
- 발표일 미확인 28건 중 27건 날짜 보완 (대학시국선언지도 집계 기준, note에 출처 표기)
- 법원별 판사회의 현황(courts) 신규 수록
- 누적 추이에 12.14 13:00 집계(127개 대학·258건) 추가
- meta 기준 시각 갱신
"""
import json, io, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(HERE, "data", "declarations.json")

d = json.load(open(PATH, encoding="utf-8"))
items = d["items"]
by_id = {i["id"]: i for i in items}

# ── 1) 새 항목 ─────────────────────────────────────────────
NEW = [
    # 법조
    dict(
        id="l-snulaw-77", name="서울대학교 법과대학 동기 77인", category="legal",
        issuer="조희대 대법원장 서울대 법대 동기 77인", type="시국성명", region="전국",
        date="2026-11-27",
        summary="조 대법원장의 서울대 법과대학 동기 77명이 시국성명을 내고 더불어민주당의 탄핵 당론 철회를 촉구했다. 재판 결과에 대한 불만을 탄핵으로 풀어서는 안 된다는 취지다.",
        source=dict(outlet="파이낸셜뉴스", title="조희대 연수원 동기 82명 뭉쳤다…“탄핵은 판결에 대한 정치적 보복”",
                    date="2026-12-01", url="https://www.fnnews.com/news/202612011847292909"),
    ),
    dict(
        id="l-sajung-lawyers-1209", name="사법파괴를 반대하는 변호사 모임", category="legal",
        issuer="사법파괴를 반대하는 변호사 모임·김문수 전 국민의힘 대선 후보", type="기자회견", region="서울",
        date="2026-12-09",
        summary="대법원 앞 긴급 기자회견에서 탄핵소추안 공동 발의를 “삼권분립에 대한 정면 도전”이라 규탄하고, 탄핵은 정치적 흉기가 되어서는 안 된다고 밝혔다. 조 대법원장은 재판을 법률과 양심에 따라 진행했을 뿐 법률 위반의 흔적이 없다고 주장했다.",
        quote="탄핵은 정치적 흉기가 돼서는 안 된다.",
        source=dict(outlet="뉴스핌", title="“삼권분립 정면 도전”…보수단체, 조희대 탄핵안 발의에 ‘반발’",
                    date="2026-12-09", url="https://newspim.com/news/view/20261209001052"),
    ),
    dict(
        id="l-parkyoungwha-1210", name="박영화 변호사 (사법연수원 13기 동기회장)", category="legal",
        issuer="박영화 변호사", type="개인 입장", region="전국",
        date="2026-12-10",
        summary="‘시일야방성대곡’ 제목의 입장문에서 “나는 오늘 이 나라 법조인으로서 목 놓아 통곡한다”며 정치권력이 사법부를 겁박하고 있다고 비판했다. 국민이 깨어나 헌법 원칙이 훼손될 때 일어나야 한다고 호소했다.",
        quote="행동하지 않는 양심은 양심이 아니다.",
        source=dict(outlet="뉴시스", title="‘조희대 동기’ 연수원 동기회장, ‘시일야방성대곡’ 입장문…“국민 깨어나야”",
                    date="2026-12-11", url="https://www.newsis.com/view/NISX20261211_0003905230"),
    ),
    dict(
        id="l-daegu-individuals-1211", name="대구 법조계 원로·변호사들 (개인 입장)", category="legal",
        issuer="이석화 전 대구지방변호사회장·강수영·이준태 변호사", type="개인 입장", region="대구",
        date="2026-12-11",
        summary="이석화 전 회장은 사법권 독립 침해라며 사법파동식 ‘법관 일괄 사표’까지 거론했다. 강수영 변호사는 일부 위법이 있더라도 파면할 중대성은 없다고, 이준태 변호사는 다수당의 권한 행사가 삼권분립의 본질에 어긋나지 않도록 경계해야 한다고 밝혔다.",
        source=dict(outlet="뉴스1", title="조희대 탄핵에 대구 법조계 우려…‘법관 일괄 사표’ 주장도",
                    date="2026-12-11", url="https://www.news1.kr/local/daegu-gyeongbuk/6383658"),
    ),
    dict(
        id="l-defense-team-1214", name="국민 대리인단 (탄핵심판 변호인단 발기)", category="legal",
        issuer="정재기 전 대한변협 부협회장 등 법조인 24명", type="공동 발기", region="전국",
        date="2026-12-14",
        summary="‘피청구인석에 선 것은 대한민국의 사법부’라는 발의문으로 탄핵심판 변호인단 구성을 시작했다. 김현 전 대한변호사협회장, 전 여성변호사회장, 전 경기중앙·경기북부지방변호사회장 등이 발기인으로 참여했다.",
        source=dict(outlet="아주경제", title="서울변회 “대법원장 탄핵 유감…헌재, 불필요한 지연없이 결론 내야”",
                    date="2026-12-14", url="https://www.ajunews.com/view/20261214083358453"),
    ),
    # 시민단체
    dict(
        id="c-ccaj-1214", name="경제정의실천시민연합", category="civic",
        issuer="경실련", type="성명", region="서울",
        date="2026-12-14",
        summary="11월 “법관 탄핵은 답이 아니다” 성명에 이어 탄핵소추 강행에 유감을 표했다. 사법부의 계엄 대응은 성찰해야 하지만 비판이 곧 탄핵 사유는 아니며, 정치가 풀어야 할 문제를 법의 판단으로 떠넘겼다고 비판했다.",
        quote="오늘 꺼내 든 탄핵이라는 칼은 내일 다른 누군가의 손에 들릴 수도 있다.",
        source=dict(outlet="경실련 (공식 성명)", title="[성명] 국회의 대법원장 탄핵소추 강행 유감이다",
                    date="2026-12-14", url="https://ccej.or.kr/posts/VntWKM6"),
    ),
    dict(
        id="c-chongkyo-1214", name="한국교원단체총연합회", category="civic",
        issuer="한국교원단체총연합회(교총)", type="논평", region="전국",
        date="2026-12-14",
        summary="논평을 통해 대법원장 탄핵소추으로 사법부의 독립과 국가기관 간 견제와 균형이 약화할 수 있다는 점을 깊이 우려한다고 밝혔다.",
        source=dict(outlet="조선일보", title="법원 6곳 판사 회의… 변호사 895명은 시국선언",
                    date="2026-12-15", url="https://www.chosun.com/national/court_law/2026/12/15/OREEZG5LI5HKRAEOZE7WPWYAYQ/"),
    ),
    dict(
        id="c-sukichong-1214", name="수도권기독교총연합회", category="civic",
        issuer="수도권기독교총연합회(수기총)", type="성명", region="서울",
        date="2026-12-14",
        summary="“사법부의 수장을 정치적 이해관계에 따라 탄핵하려는 시도는 사법부를 권력의 시녀로 전락시키려는 불의한 행위”라며, 정치권에 탄핵 시도 중단과 삼권분립 존중을 촉구했다.",
        source=dict(outlet="기독일보", title="수기총 “대법원장 탄핵소추, 사법부 독립성 훼손… 반헌법적”",
                    date="2026-12-14", url="https://www.christiandaily.co.kr/news/169181"),
    ),
    dict(
        id="c-hangyoyeon-1214", name="한국교회연합", category="civic",
        issuer="한국교회연합(한교연)", type="성명", region="전국",
        date="2026-12-14",
        summary="탄핵소추안 가결을 규탄하며 소추 사유마다 반박하고, 하나의 정당이 입법부와 행정부에 이어 사법부까지 장악하려는 시도는 독재의 전형이라고 비판했다. 헌재에 국민이 납득할 공정한 판단을 조속히 내려달라고 촉구했다.",
        source=dict(outlet="월드미션신문", title="한국교회연합, 국회의 대법원장 탄핵소추안 가결 규탄",
                    date="2026-12-14", url="http://www.wmnews.co.kr/bbs/board.php?bo_table=10&wr_id=1392"),
    ),
    dict(
        id="c-kbcc-1211", name="한국기독교보수교단총연합회", category="civic",
        issuer="한국기독교보수교단총연합회 (박동호 대표회장)", type="시국성명", region="전국",
        date="2026-12-11",
        summary="개별 판결에 대한 정치적 불만과 재판 과정의 위법행위는 구분해야 한다며, 국회의 탄핵소추권이 법관의 판단을 압박하는 수단으로 쓰여서는 안 된다고 밝혔다. 국회에는 소추 근거 공개를, 헌재에는 사유별 판단 근거를 밝혀달라고 요구했다.",
        source=dict(outlet="기독일보", title="한국기독교보수교단총연합회, 조희대 대법원장 탄핵소추 근거 공개 촉구",
                    date="2026-12-11", url="https://www.christiandaily.co.kr/news/169037"),
    ),
    dict(
        id="c-63youth-1214", name="6·3청년연대", category="civic",
        issuer="6·3청년연대", type="기자회견", region="서울",
        date="2026-12-14",
        summary="서울고법 정문 앞 기자회견에서 탄핵소추 반대 입장을 밝히고, 헌재 탄핵심판도 정치적 이해관계에 영향받지 말고 헌법과 법률에 따라 공정하게 이뤄져야 한다고 촉구했다. 이번 주 헌재 인근에서 출퇴근 시간 1인 시위를 이어가겠다고 예고했다.",
        quote="어떠한 정치권력도 사법부의 독립을 침해할 수 없다는 것이 대한민국 헌법의 원칙이다.",
        source=dict(outlet="경향신문", title="헌재·국회·법원 등 곳곳서 보수단체 “대법원장 탄핵 반대” 목소리",
                    date="2026-12-14", url="https://news.nate.com/view/20261214n29579"),
    ),
    dict(
        id="c-seomin-1214", name="서민민생대책위원회", category="civic",
        issuer="서민민생대책위원회", type="집회", region="서울",
        date="2026-12-14",
        summary="여의도 국회 앞에서 탄핵 반대 집회를 열고 ‘삼권분립 지켜내자’, ‘입법독재 강력 규탄’, ‘이재명 재판 재개’ 등을 적은 손팻말 시위를 진행했다. 시민 30여 명이 참여했다.",
        source=dict(outlet="경향신문", title="헌재·국회·법원 등 곳곳서 보수단체 “대법원장 탄핵 반대” 목소리",
                    date="2026-12-14", url="https://news.nate.com/view/20261214n29579"),
    ),
    dict(
        id="c-shinjayu-1209", name="신자유연대", category="civic",
        issuer="신자유연대", type="집회", region="서울",
        date="2026-12-09",
        summary="서울중앙지법 인근에서 집회를 열고 탄핵 추진이 사법부 독립성을 훼손하는 행위라고 규탄했다. 집회 뒤 교대역~강남역 구간 행진을 이어갔다.",
        source=dict(outlet="뉴스핌", title="“삼권분립 정면 도전”…보수단체, 조희대 탄핵안 발의에 ‘반발’",
                    date="2026-12-09", url="https://newspim.com/news/view/20261209001052"),
    ),
    dict(
        id="c-teukkwon-1209", name="특권폐지국민운동본부", category="civic",
        issuer="특권폐지국민운동본부", type="기자회견", region="서울",
        date="2026-12-09",
        summary="대검찰청 앞에서 기자회견을 열고 법치주의 회복과 사법부 정상화를 촉구하며 탄핵소추안 공동 발의를 비판했다.",
        source=dict(outlet="뉴스핌", title="“삼권분립 정면 도전”…보수단체, 조희대 탄핵안 발의에 ‘반발’",
                    date="2026-12-09", url="https://newspim.com/news/view/20261209001052"),
    ),
    dict(
        id="c-national-action-1213", name="사법파괴 저지 국민행동", category="civic",
        issuer="사법파괴저지국민행동", type="집회", region="서울",
        date="2026-12-13",
        summary="안국역 인근에서 집회를 열고 “계엄도 반대, 탄핵도 반대”, “입법독재 저지하자” 등을 외쳤다. 참가자 40여 명은 헌재에 탄핵소추안을 신속히 기각하라고 촉구했다.",
        source=dict(outlet="매일한국", title="조희대 대법원장 탄핵 추진 규탄 집회…“사법파괴 저지”",
                    date="2026-12-13", url="https://mailhankook.kr/news/151860/"),
    ),
    # 고교·중등
    dict(
        id="s-bopyeong-pangyo", name="보평고등학교·판교고등학교", category="school",
        issuer="보평고·판교고 학생 50여 명", type="시국선언문", region="경기",
        date="2026-12-12",
        summary="‘사법부 독립 수호와 헌정 질서의 회복을 촉구하며’라는 제목의 공동 시국선언문을 냈다. 사법부 독립은 특정 개인이 아닌 국민의 공정한 재판을 보장하기 위한 헌법적 가치라며 “전국의 학생들이여 침묵하지 말라”고 했다.",
        source=dict(outlet="조선일보", title="“청소년들, 침묵해선 안 돼”… 중·고생도 시국선언 동참",
                    date="2026-12-14", url="https://www.chosun.com/national/education/2026/12/14/KF7YY3TIQZDILJUYPN6HGTLGC4/"),
    ),
    dict(
        id="s-bomun", name="대전 보문고등학교", category="school",
        issuer="보문고 학생들", type="시국선언", region="대전",
        date="2026-12-12",
        summary="SNS에 선언문을 올리고 “재판 내용이 곧바로 탄핵 사유가 된다면 어느 법관이 소신껏 판결하겠느냐”고 물었다.",
        source=dict(outlet="조선일보", title="“청소년들, 침묵해선 안 돼”… 중·고생도 시국선언 동참",
                    date="2026-12-14", url="https://www.chosun.com/national/education/2026/12/14/KF7YY3TIQZDILJUYPN6HGTLGC4/"),
    ),
    dict(
        id="s-yongin", name="용인 고등학교 2학년 학생 2명", category="school",
        issuer="경기 용인 소재 고등학교 2학년 학생 2명", type="시국선언문", region="경기",
        date="2026-12-13",
        summary="‘그대들이 외치던 민주는 어디에 갔는가?’라는 제목의 선언문을 언론사에 전달해, 탄핵소추는 삼권분립 유지를 위해 부여된 권한이지 파괴를 위한 권한이 아니라고 비판했다. 범여권의 탄핵소추권 남용 중단과 대국민 사과, 헌재의 공정한 심판을 촉구했다.",
        quote="탄핵소추는 삼권분립 유지를 위해 부여된 권한이지, 파괴를 위한 권한이 아니다.",
        source=dict(outlet="뉴스핌", title="경기도 교복입은 10대 학생들 시국선언 확산…“삼권분립 흔들려”",
                    date="2026-12-14", url="https://newspim.com/news/view/20261214001294"),
    ),
    # 국내 언론
    dict(
        id="m-chosun-5", name="조선일보", category="media", issuer="사설", type="사설", region="전국",
        date="2026-12-15",
        summary="탄핵 규탄 시국선언이 대학 100곳을 넘어 중·고교로 번지고, 판사회의와 변호사 시국선언, 범국민 서명(하루 30만 명)까지 이어졌다고 전했다. 여권이 ‘시험 권력’이라는 없는 용어로 탄핵을 정당화하며 국민을 계몽 대상으로 여긴다고 비판했다.",
        source=dict(outlet="조선일보", title="[사설] 들불처럼 번지는 탄핵 반대, 국민들도 “잘 모른다” 가르칠 건가",
                    date="2026-12-15", url="https://www.chosun.com/opinion/editorial/2026/12/15/OPMUDHYVXVCQ5FPS3JBS5RTERA/"),
    ),
    dict(
        id="m-joongang-4", name="중앙일보", category="media", issuer="사설", type="사설", region="전국",
        date="2026-12-14",
        summary="2년 전 비상계엄 규탄에 앞장섰던 대학생들이 이번엔 대법원장 탄핵에 반대하고 있다는 점을 주목하며, 이는 진영의 문제가 아니라 어떤 권력이든 헌법이 정한 한계를 지키라는 요구라고 짚었다. 이 목소리를 흘려듣는다면 여당은 국민의 외면을 받게 될 것이라고 경고했다.",
        source=dict(outlet="중앙일보", title="[사설] 계엄 규탄에서 이젠 탄핵 성토로…역풍 거센 대법원장 탄핵",
                    date="2026-12-14", url="https://www.joongang.co.kr/article/25487184"),
    ),
    dict(
        id="m-asiatoday-1210", name="아시아투데이", category="media", issuer="사설", type="사설", region="전국",
        date="2026-12-10",
        summary="탄핵사유서가 논리적 모순과 자의적 법 해석으로 채워졌다며, 법에 명시되지도 않은 의무를 문제 삼아 대법원장 파면까지 요구했다고 비판했다. 같은 신속 재판을 두고 사건에 따라 ‘졸속’과 ‘지연’이라는 정반대 잣대를 들이댔다고 지적했다.",
        source=dict(outlet="아시아투데이", title="[사설] 끝내 대법원장 탄핵… 민주주의 ‘초석’ 무너졌다",
                    date="2026-12-10", url="https://www.asiatoday.co.kr/kn/view.php?key=20261210010004485"),
    ),
    # 외신
    dict(
        id="i-ap-1210", name="AP 통신", category="foreign", issuer="Associated Press", type="보도", region="해외",
        date="2026-12-10",
        summary="한국 국회가 사상 처음으로 대법원장을 탄핵했다며 헌재 심판이 시작될 예정이라고 전하고, 탄핵에 반대하는 측에서는 이번 조치가 사법부 독립성을 훼손할 수 있다고 우려한다고 함께 보도했다.",
        source=dict(outlet="파이낸셜뉴스", title="조희대 탄핵 가결에 외신 “韓 사법부 독립성 훼손 우려”",
                    date="2026-12-10", url="https://www.fnnews.com/news/202612102256232348"),
    ),
    dict(
        id="i-reuters-1214", name="로이터 (심리 절차 설명 기사)", category="foreign", issuer="Reuters", type="보도", region="해외",
        date="2026-12-14",
        summary="대법원장 탄핵심판 절차를 설명하며, 이번 탄핵이 정치적 반발을 불러일으키고 사법부 독립에 대한 의문을 제기했다고 전했다. 100개 넘는 대학의 243건 시국선언과 1,000명 넘는 로스쿨생 성명, 유엔 특별보고관의 우려도 함께 소개했다.",
        source=dict(outlet="Reuters (StreetInsider 게재)", title="Explainer-How will South Korea’s unprecedented impeachment trial of its chief justice unfold?",
                    date="2026-12-14", url="https://www.streetinsider.com/Reuters/Explainer-How+will+South+Koreas+unprecedented+impeachment+trial+of+its+chief+justice+unfold/27468899.html"),
    ),
]

existing_ids = {i["id"] for i in items}
for it in NEW:
    if it["id"] in existing_ids:
        raise SystemExit("duplicate id: " + it["id"])
    items.append(it)

# ── 2) 발표일 미확인 항목 날짜 보완 ────────────────────────
# 근거: 대학시국선언지도(2026-12-15 00:00 집계)의 대학별 게시 일시
DATE_FILL = {
    "u-skk": ("2026-12-11", "총학생회 연석중앙운영위원회 게시 12.11 23:04"),
    "u-khu": ("2026-12-11", "연석중앙운영위원회 게시 12.11 22:12"),
    "u-hongik": ("2026-12-13", "서울캠퍼스 제60대 총학생회 게시 12.13 18:11"),
    "u-sejong": ("2026-12-12", "제43대 중앙운영위원회 게시 12.12 15:02"),
    "u-kookmin": ("2026-12-12", "총학생회 비상대책위원회 게시 12.12 22:04"),
    "u-dongguk": ("2026-12-12", "비상대책위원회 운영위원회 게시 12.12 16:42"),
    "u-kwangwoon": ("2026-12-13", "제53대 총학생회 게시 12.13 13:40"),
    "u-soongsil": ("2026-12-13", "총학생회 게시 12.13 13:31"),
    "u-hufs": ("2026-12-11", "양캠퍼스 총학생회 중앙운영위원회 게시 12.11 23:21"),
    "u-uos": ("2026-12-11", "총학생회 게시 12.11 22:05"),
    "u-smu": ("2026-12-12", "서울·천안캠퍼스 중앙운영위원회 게시 12.12 19:08"),
    "u-seokyeong": ("2026-12-11", "중앙운영위원회 게시 12.11 15:36"),
    "u-sahmyook": ("2026-12-12", "제66대 총학생회 비상대책위원회 게시 12.12 13:28"),
    "u-hansung": ("2026-12-12", "제41대 총학생회 게시 12.12 05:46"),
    "u-myongji": ("2026-12-12", "인문캠퍼스 제53대 중앙운영위원회 게시 12.12 17:14"),
    "u-dankook": ("2026-12-11", "죽전·천안 총학생회장단 게시 12.11 21:33"),
    "u-dcatholic": ("2026-12-13", "총학생회 게시 12.13 20:04"),
    "u-handong": ("2026-12-11", "총학생회 중앙운영위원회 게시 12.11 22:12"),
    "u-mokpo": ("2026-12-11", "총학생회 게시 12.11 18:29"),
    "u-sunchon": ("2026-12-11", "총학생회 게시 12.11 19:24"),
    "u-gunsan": ("2026-12-12", "총학생회 게시 12.12 20:19"),
    "u-wonkwang": ("2026-12-13", "제57대 총학생회 게시 12.13 16:15"),
    "u-jj": ("2026-12-12", "제53대 총학생회 게시 12.12 19:37"),
    "u-kangwon": ("2026-12-11", "강릉캠퍼스 12.11 23:42 → 원주 12.12 00:17 → 춘천 12.12 02:00 → 삼척 12.12 03:40 순으로 게시"),
    "u-unist": ("2026-12-11", "학부 총학생회 중앙비상대책위원회 게시 12.11 11:59"),
    "u-jeju": ("2026-12-12", "제58대 총학생회 게시 12.12 19:17"),
}
for iid, (dt, when) in DATE_FILL.items():
    it = by_id[iid]
    assert it["date"] is None, iid
    it["date"] = dt
    note = f"게시 {when} · 대학시국선언지도 집계 기준."
    it["note"] = note

# LAWASIA 성명 발표일
law = by_id["i-lawasia"]
law["date"] = "2026-11-26"
law["note"] = "LAWASIA 공식 성명(PDF) 발표일은 2026-11-26. 국내 보도도 같은 날 나왔다."

# 변호사 연명서명 190명으로 늘어난 사실 보강
sen = by_id["l-senior159-1210"]
extra = "정재기 전 대한변협 부협회장의 연명 서명으로 시작해, 12.10 오후에는 190명으로 늘었다."
sen["note"] = (sen.get("note") + " " + extra).strip() if sen.get("note") else extra

# ── 3) 누적 추이에 12.14 13:00 집계 추가 ───────────────────
series = d["trend"]["university_series"]
if not any(s.get("t", "").startswith("2026-12-14T13:00") for s in series):
    series.append(dict(
        t="2026-12-14T13:00+09:00", label="12.14 13:00", universities=127, declarations=258,
        source="데일리안", url="https://www.dailian.co.kr/news/view/1727029/127%EA%B0%9C-%EB%8C%80%ED%95%99%EC%84%9C-258%EA%B1%B4-%EC%8B%9C%EA%B5%AD%EC%84%A0%EC%96%B8%EB%8C%80%EB%B2%95-2026",
    ))
    series.sort(key=lambda s: s["t"])

# ── 4) 법원별 판사회의 현황 ────────────────────────────────
YNA_SEOULFAM = "https://www.yna.co.kr/view/AKR20261214159000004"
YNA_SEOULHIGH = "https://www.yna.co.kr/view/AKR20261214159052004"
YNA_BUSAN = "https://www.yna.co.kr/view/AKR20261209114800051"
NIS_CENTRAL = "https://www.yna.co.kr/view/AKR20261214090051004"
EDI_BUKBU = "https://www.edaily.co.kr/News/Read?newsId=03903206645678520"
AT_DAEGU = "https://www.asiatoday.co.kr/kn/view.php?key=20261215010005709"
NIS_SCHEDULE = "https://www.newsis.com/view/NISX20261214_0003908679"
CS_6COURTS = "https://www.chosun.com/national/court_law/2026/12/15/OREEZG5LI5HKRAEOZE7WPWYAYQ/"
HANI_CHANGWON = "https://www.hani.co.kr/arti/society/society_general/1289141.html"
JOONG_JUDGES = "https://www.joongang.co.kr/article/25484803"
YTN_DAEGU = "https://www.ytn.co.kr/_ln/0115_202612091348071778"
CS_22COURTS = "https://www.chosun.com/national/court_law/2026/12/14/6MSEKMRIJBEV7GMGAO5X5D3SDI/"

d["courts"] = dict(
    note="각급 법원이 판사회의를 열어 탄핵소추에 대해 어떤 입장을 냈는지 보도로 확인된 범위에서 정리했습니다. 일정은 2026-12-14 보도 기준이며, ‘입장 없음’은 탄핵과 무관한 안건만 다뤘거나 의결 정족수에 못 미친 경우입니다.",
    items=[
        dict(date="2026-11-25", court="창원지법 전체판사회의", status="표명", detail="재판을 이유로 한 법관 탄핵은 헌법 가치를 훼손한다는 입장", source=dict(outlet="한겨레", url=HANI_CHANGWON)),
        dict(date="2026-11-30", court="전국법관대표회의", status="표명", detail="참석 법관 110명 중 91명 찬성", source=dict(outlet="중앙일보", url=JOONG_JUDGES)),
        dict(date="2026-12-04", court="전국법원장회의", status="표명", detail="법원장 46명 공동 입장", source=dict(outlet="한국경제", url="https://www.hankyung.com/article/2026120624411")),
        dict(date="2026-12-07", court="서울중앙지법 부장·단독판사회의", status="표명", detail="“부당한 탄핵 등 정치적 시도 반대” 채택", source=dict(outlet="연합뉴스", url=NIS_CENTRAL)),
        dict(date="2026-12-07", court="부산고법 전체판사회의", status="없음", detail="탄핵 관련 안건이 상정되지 않음", source=dict(outlet="연합뉴스", url=YNA_BUSAN)),
        dict(date="2026-12-08", court="청주지법 전체판사회의", status="없음", detail="탄핵 관련 안건 미상정", source=dict(outlet="연합뉴스", url=YNA_BUSAN)),
        dict(date="2026-12-08", court="대구지법 부장판사회의", status="표명", detail="“정치적 이유로 탄핵 제도 남용 반대”", source=dict(outlet="YTN", url=YTN_DAEGU)),
        dict(date="2026-12-09", court="부산지법 전체판사회의", status="없음", detail="재적 83명 중 47명 참석, 내규만 심의", source=dict(outlet="연합뉴스", url=YNA_BUSAN)),
        dict(date="2026-12-11", court="광주가정법원 전체판사회의", status="표명", detail="법관 8명 전원 입장", source=dict(outlet="조선일보", url=CS_22COURTS)),
        dict(date="2026-12-14", court="서울고법 전체판사회의", status="표명", detail="참여 122명 중 121명 찬성", source=dict(outlet="연합뉴스", url=YNA_SEOULHIGH)),
        dict(date="2026-12-14", court="서울가정법원 전체판사회의", status="표명", detail="재적 37명 중 31명 참석, 29명 찬성", source=dict(outlet="연합뉴스", url=YNA_SEOULFAM)),
        dict(date="2026-12-14", court="서울북부지법 부장판사회의", status="표명", detail="부장판사 23명 전원 찬성", source=dict(outlet="이데일리", url=EDI_BUKBU)),
        dict(date="2026-12-14", court="대구지법 전체판사회의", status="표명", detail="재적 87명 중 62명 참석, 56명 찬성", source=dict(outlet="아시아투데이", url=AT_DAEGU)),
        dict(date="2026-12-14", court="대구고법 전체판사회의", status="표명", detail="참석 20명 만장일치", source=dict(outlet="조선일보", url=CS_6COURTS)),
        dict(date="2026-12-14", court="서울중앙지법 부장판사 2차 회의", status="없음", detail="정족수 79명에 70명, 27분 만에 산회", source=dict(outlet="연합뉴스", url=NIS_CENTRAL)),
        dict(date="2026-12-15", court="서울회생법원·특허법원·전주지법·제주지법", status="예정", detail="판사회의 예정", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
        dict(date="2026-12-16", court="부산가정법원·광주지법", status="예정", detail="판사회의 예정", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
        dict(date="2026-12-17", court="수원·의정부·대전지법", status="예정", detail="판사회의 예정", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
        dict(date="2026-12-18", court="서울남부·북부·서부지법", status="예정", detail="판사회의 예정", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
        dict(date="2026-12-21", court="서울행정법원·수원고법·대전고법·부산회생법원·의정부지법 고양지원", status="예정", detail="판사회의 예정", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
        dict(date="2026-12-21", court="전국법관대표회의 임시회의", status="예정", detail="사법연수원에서 임시회의 소집", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
        dict(date="2026-12-22", court="울산지법", status="예정", detail="판사회의 예정", source=dict(outlet="뉴시스", url=NIS_SCHEDULE)),
    ],
)

# ── 5) meta 갱신 ──────────────────────────────────────────
d["meta"]["as_of"] = "2026-12-15T01:00:00+09:00"
d["meta"]["as_of_label"] = "2026년 12월 15일 01:00 기준"
base_scope = d["meta"]["scope"]
add_scope = "법원별 판사회의 현황은 보도로 확인된 개최 여부와 표명 결과만 정리했고, 아직 열리지 않은 회의는 ‘예정’으로 구분했습니다."
if add_scope not in base_scope:
    d["meta"]["scope"] = base_scope + " " + add_scope

json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("items:", len(items))
from collections import Counter
print(dict(Counter(i["category"] for i in items)))
print("courts:", len(d["courts"]["items"]), "series:", len(d["trend"]["university_series"]))
print("null dates:", sum(1 for i in items if not i.get("date")))

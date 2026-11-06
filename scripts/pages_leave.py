# -*- coding: utf-8 -*-
"""우아연봉 확장 2: 육아휴직 급여·출산전후휴가 급여·연차수당·연장/야간 근로수당. build_site.main() 에서 호출.
기준(2026): 육아휴직급여 1~3개월 상한 250만·4~6개월 200만·7개월~ 통상임금 80% 상한 160만, 하한 70만, 사후지급금 폐지 /
6+6 부모육아휴직(부모 모두 휴직, 생후 18개월 이내) 첫 6개월 상한 250·250·300·350·400·450만 /
출산전후휴가급여 월 상한 220만(고용노동부·생활법령정보 안내, 2025년 이전 210만). 출처는 페이지 하단에 명시."""
from common import *
from pages_labor import table, chips, k

MH = 209                                         # 월 소정근로시간(주 40시간 + 주휴, 소수 올림)
STEPS = list(range(100, 601, 10))                # 월 통상임금(만원)
STEPS_W = [s for s in STEPS if s >= 150]         # 연차·초과근로 페이지(시급 환산이 의미 있는 구간)

def nb(lst, v, kk=3):
    i = lst.index(v); return lst[max(0, i - kk): i + kk + 1]

def nearest_monthly(m):
    steps = list(range(150, 1001, 10)); return min(steps, key=lambda s: abs(s - m))

# ───────────────────────── 육아휴직 급여 ─────────────────────────
PL_CAP_STD = [2_500_000] * 3 + [2_000_000] * 3 + [1_600_000] * 6          # 1~12개월 월 상한
PL_CAP_66 = [2_500_000, 2_500_000, 3_000_000, 3_500_000, 4_000_000, 4_500_000] + [1_600_000] * 6
PL_FLOOR = 700_000

def pl_pay(w, mon, six6=False):
    base = w * (1.0 if mon <= 6 else 0.8)
    cap = (PL_CAP_66 if six6 else PL_CAP_STD)[mon - 1]
    return min(max(base, PL_FLOOR), cap)

def pl_total(w, six6=False, months=12): return sum(pl_pay(w, i, six6) for i in range(1, months + 1))

PL_SRC = "고용노동부·생활법령정보(easylaw.go.kr) 안내"
PL_NOTE = ("육아휴직 급여는 통상임금의 100%%(1~6개월)·80%%(7개월~)를 상·하한 안에서 매월 지급하며, 복직 후 지급하던 사후지급금은 2025년부터 없어졌습니다. "
           "6+6 부모육아휴직제는 자녀가 생후 18개월 이내이고 부모가 모두 육아휴직을 쓸 때 각자 첫 6개월에 적용됩니다. "
           "육아휴직 시작 전 고용보험 피보험단위기간 180일 이상 등 요건과 실제 금액은 고용24·고용센터에서 확인하세요(출처: %s). 이 페이지는 월 통상임금이 일정하다고 가정한 계산입니다." % PL_SRC)

def page_pl(m):
    w = m * 10000; path = "/parental-leave/%d/" % m
    a, b, c = pl_pay(w, 1), pl_pay(w, 4), pl_pay(w, 7)
    tot, tot66 = pl_total(w), pl_total(w, True)
    rows = []
    for i in range(1, 13):
        rows.append(["%d개월차" % i, "%s%%" % ("100" if i <= 6 else "80"), won(pl_pay(w, i)) + "원", won(pl_pay(w, i, True)) + "원"])
    rows.append(["<b>12개월 합계</b>", "", "<b>%s원</b>" % won(tot), "<b>%s원</b>" % won(tot66)])
    t = table(["기간", "통상임금 대비", "일반 육아휴직 급여", "6+6 부모육아휴직(각자)"], rows, (2, 3))
    near = nb(STEPS, m)
    nt = table(["월 통상임금", "1~3개월", "7개월~", "12개월 합계", "6+6 12개월 합계"], [
        [('<a href="/parental-leave/%d/">%s만원</a>' % (v, k(v))) if v != m else "<b>%s만원</b>" % k(v), won(pl_pay(v * 10000, 1)) + "원", won(pl_pay(v * 10000, 7)) + "원",
         won(pl_total(v * 10000)) + "원", won(pl_total(v * 10000, True)) + "원"] for v in near], (1, 2, 3, 4))
    capnote = ""
    if w * 1.0 > 2_500_000: capnote = "월 통상임금이 상한(250만원)을 넘어 급여가 상한에 걸립니다. "
    lead = (f"<p class=\"lead\">월 통상임금 <b>{k(m)}만원</b>이면 육아휴직 급여는 1~3개월 월 <b>{won(a)}원</b>, 4~6개월 월 <b>{won(b)}원</b>, 7개월 이후 월 <b>{won(c)}원</b>이고 "
            f"12개월을 쓰면 총 <b>{won(tot)}원</b>을 받습니다. {capnote}부모가 모두 쓰는 6+6 제도를 이용하면 첫 6개월 상한이 월 250→450만원으로 올라 각자 12개월 합계 {won(tot66)}원(일반보다 {won(tot66 - tot)}원 많음)입니다.</p>")
    chips_ = [("육아휴직 급여 표", "/parental-leave/"), ("출산휴가 급여 %s만원" % k(m), "/maternity-leave/%d/" % m)]
    if m >= 150: chips_.append(("월급 %s만원 실수령액" % k(nearest_monthly(m)), "/monthly/%d/" % nearest_monthly(m)))
    chips_.append(("실업급여", "/unemployment/"))
    body = f"""
<div class="page-head"><h1>월급 {k(m)}만원 육아휴직 급여 — 12개월 총 {man(tot)}만원 (2026)</h1><p>1~3개월·4~6개월·7개월 이후 월별 급여 · 6+6 부모육아휴직 비교</p></div>
{lead}
<div class="stat-row"><div class="stat"><small>1~3개월(월)</small><b>{won(a)}원</b></div><div class="stat"><small>4~6개월(월)</small><b>{won(b)}원</b></div><div class="stat"><small>7개월~(월)</small><b>{won(c)}원</b></div></div>
{ad()}
<h2 class="group-title">📅 월별 육아휴직 급여</h2>
{t}
<p class="note">{PL_NOTE}</p>
<h2 class="group-title">📈 비슷한 월급의 육아휴직 급여</h2>
{nt}
{chips(chips_)}
<div class="note-box">월 통상임금은 기본급과 매월 고정적으로 받는 수당을 합친 세전 금액입니다. 육아휴직 급여는 소득세·4대보험 공제 전 금액이 아니라 지급액 기준이며, 상한·하한은 법령 개정 시 달라질 수 있습니다.</div>
"""
    faq = [(f"월급 {k(m)}만원이면 육아휴직 급여는 얼마인가요?", f"1~3개월 월 {won(a)}원, 4~6개월 월 {won(b)}원, 7개월 이후 월 {won(c)}원이며 12개월이면 총 {won(tot)}원입니다."),
           ("6+6 부모육아휴직제는 무엇이 다른가요?", f"부모가 모두 육아휴직을 쓰면 첫 6개월 상한이 250·250·300·350·400·450만원으로 높아집니다. 월급 {k(m)}만원 기준 각자 12개월 합계는 {won(tot66)}원입니다."),
           ("육아휴직 급여에서 일부를 나중에 주나요?", "아니요. 복직 후에 주던 사후지급금 제도가 2025년부터 없어져 매월 전액을 받습니다.")]
    write(path, layout(path, f"월급 {k(m)}만원 육아휴직 급여 — 12개월 총 {man(tot)}만원 (2026)",
        f"월 통상임금 {k(m)}만원 육아휴직 급여. 1~3개월 월 {man(a)}만원, 4~6개월 월 {man(b)}만원, 7개월 이후 월 {man(c)}만원, 12개월 총 {man(tot)}만원과 6+6 부모육아휴직 비교.",
        body, faq, [("홈", "/"), ("육아휴직 급여", "/parental-leave/"), ("월급 %s만원" % k(m), path)]), "0.6")

def page_pl_hub():
    rows = [['<a href="/parental-leave/%d/">%s만원</a>' % (v, k(v)), won(pl_pay(v * 10000, 1)) + "원", won(pl_pay(v * 10000, 4)) + "원", won(pl_pay(v * 10000, 7)) + "원", won(pl_total(v * 10000)) + "원", won(pl_total(v * 10000, True)) + "원"]
            for v in STEPS if v % 50 == 0]
    t = table(["월 통상임금", "1~3개월", "4~6개월", "7개월~", "12개월 합계", "6+6 12개월 합계"], rows, (1, 2, 3, 4, 5))
    cap_rows = table(["구분", "1~3개월", "4~6개월", "7개월~12개월"], [["일반 육아휴직", "통상임금 100%, 상한 250만", "통상임금 100%, 상한 200만", "통상임금 80%, 상한 160만"],
                                                      ["6+6 (각자 첫 6개월)", "상한 250·250·300만", "상한 350·400·450만", "통상임금 80%, 상한 160만"], ["공통 하한", "월 70만원", "월 70만원", "월 70만원"]])
    body = f"""
<div class="page-head"><h1>육아휴직 급여 계산 — 월급별 12개월 급여표 (2026)</h1><p>일반 육아휴직과 6+6 부모육아휴직 · 상한·하한 · 사후지급금 폐지</p></div>
<p class="lead"><b>육아휴직 급여</b>는 통상임금의 100%(1~6개월)와 80%(7개월~)를 월 상한·하한 안에서 줍니다. 상한은 일반 기준 1~3개월 250만원, 4~6개월 200만원, 7개월 이후 160만원이고 하한은 월 70만원입니다. 월 통상임금 300만원이면 12개월 총 {won(pl_total(3_000_000))}원, 부모가 모두 휴직하는 6+6이면 각자 {won(pl_total(3_000_000, True))}원입니다. 월급을 눌러 개월별 급여를 확인하세요.</p>
{ad()}
{cap_rows}
{t}
<p class="note">{PL_NOTE}</p>
{chips([("출산휴가 급여", "/maternity-leave/"), ("실업급여", "/unemployment/"), ("연말정산", "/yearend/"), ("월급 실수령액", "/monthly/")])}
"""
    faq = [("육아휴직 급여 상한은 얼마인가요?", "일반 기준 1~3개월 월 250만원, 4~6개월 월 200만원, 7개월 이후 월 160만원이고 하한은 월 70만원입니다."),
           ("6+6 부모육아휴직제란?", "자녀가 생후 18개월 이내일 때 부모가 모두 육아휴직을 쓰면 각자 첫 6개월 동안 통상임금 100%를 월 상한 250~450만원 안에서 지급하는 제도입니다."),
           ("육아휴직 급여는 얼마나 걸려 받나요?", "고용센터에 신청하면 심사 후 지급되며 매월 또는 휴직 종료 후 일괄 신청할 수 있습니다. 자세한 절차는 고용24에서 확인하세요.")]
    write("/parental-leave/", layout("/parental-leave/", "육아휴직 급여 계산 — 월급별 12개월 급여표 (2026)", "월 통상임금별 육아휴직 급여 표. 1~3개월 상한 250만원, 4~6개월 200만원, 7개월 이후 160만원과 6+6 부모육아휴직 비교.",
        body, faq, [("홈", "/"), ("육아휴직 급여", "/parental-leave/")], coupang=True), "0.9")

# ───────────────────────── 출산전후휴가 급여 ─────────────────────────
ML_CAP = 2_200_000                                # 30일(월) 상한
ML_NOTE = ("출산전후휴가는 90일(다태아 120일)이며 출산 후 45일(다태아 60일) 이상이어야 합니다. 우선지원대상기업(대부분의 중소기업)은 휴가 전체를 고용보험이 지급하고, 대규모기업은 최초 60일(다태아 75일)을 회사가 통상임금으로 주고 나머지를 고용보험이 지급합니다. "
           "고용보험 지급분은 30일당 220만원 한도입니다(2026년 기준, 출처: 고용노동부·생활법령정보. 2025년까지는 210만원이었고 일부 안내문이 아직 이전 금액을 싣고 있으니 신청 전 고용24에서 확인하세요). 휴가 종료일 전 피보험단위기간 180일 이상이어야 합니다.")

def ml_small(w, days):          # 우선지원대상기업: 고용보험이 전 기간 지급(30일 220만 한도)
    return min(w / 30.0 * days, ML_CAP / 30.0 * days)

def ml_large(w, days, firm):    # 대규모기업: 회사 firm일 통상임금 + 고용보험 나머지(한도)
    return w / 30.0 * firm + min(w / 30.0 * (days - firm), ML_CAP / 30.0 * (days - firm))

def page_ml(m):
    w = m * 10000; path = "/maternity-leave/%d/" % m
    s90, s120 = ml_small(w, 90), ml_small(w, 120)
    l90, l120 = ml_large(w, 90, 60), ml_large(w, 120, 75)
    rows = [["우선지원대상기업(중소기업)", "90일(단태아)", won(s90) + "원", "고용보험 전액 (월 상한 220만)"],
            ["우선지원대상기업(중소기업)", "120일(다태아)", won(s120) + "원", "고용보험 전액"],
            ["대규모기업", "90일(단태아)", won(l90) + "원", "회사 60일 %s원 + 고용보험 30일 %s원" % (won(w / 30.0 * 60), won(min(w, ML_CAP)))],
            ["대규모기업", "120일(다태아)", won(l120) + "원", "회사 75일 %s원 + 고용보험 45일 %s원" % (won(w / 30.0 * 75), won(min(w / 30.0 * 45, ML_CAP / 30.0 * 45)))]]
    t = table(["기업 구분", "휴가 기간", "휴가 중 수령액(통상임금 기준)", "내역"], rows, (2,))
    near = nb(STEPS, m)
    nt = table(["월 통상임금", "중소기업 90일", "대규모기업 90일"], [[('<a href="/maternity-leave/%d/">%s만원</a>' % (v, k(v))) if v != m else "<b>%s만원</b>" % k(v), won(ml_small(v * 10000, 90)) + "원", won(ml_large(v * 10000, 90, 60)) + "원"] for v in near], (1, 2))
    capnote = "월 통상임금이 상한(220만원)을 넘어 고용보험 지급분이 상한에 걸립니다. " if w > ML_CAP else "월 통상임금이 상한(220만원) 이하라 통상임금 전액을 받습니다. "
    lead = (f"<p class=\"lead\">월 통상임금 <b>{k(m)}만원</b>이면 출산전후휴가 90일 동안 받는 돈은 우선지원대상기업(중소기업)에서 <b>{won(s90)}원</b>, 대규모기업에서 <b>{won(l90)}원</b>입니다. "
            f"{capnote}다태아(120일)이면 각각 {won(s120)}원, {won(l120)}원입니다.</p>")
    chips_ = [("출산휴가 급여 표", "/maternity-leave/"), ("육아휴직 급여 %s만원" % k(m), "/parental-leave/%d/" % m)]
    if m >= 150: chips_.append(("월급 %s만원 실수령액" % k(nearest_monthly(m)), "/monthly/%d/" % nearest_monthly(m)))
    body = f"""
<div class="page-head"><h1>월급 {k(m)}만원 출산휴가 급여 — 90일 {man(s90)}만원 (2026)</h1><p>출산전후휴가 90일·120일 · 중소기업과 대규모기업 비교</p></div>
{lead}
<div class="stat-row"><div class="stat"><small>중소기업 90일</small><b>{won(s90)}원</b></div><div class="stat"><small>대규모기업 90일</small><b>{won(l90)}원</b></div><div class="stat"><small>고용보험 월 상한</small><b>{won(ML_CAP)}원</b></div></div>
{ad()}
<h2 class="group-title">🍼 기업 구분·기간별 출산휴가 급여</h2>
{t}
<p class="note">{ML_NOTE}</p>
<h2 class="group-title">📈 비슷한 월급의 출산휴가 급여</h2>
{nt}
{chips(chips_)}
<div class="note-box">통상임금은 기본급과 매월 고정 수당을 합친 세전 금액이고 1일 통상임금은 월 통상임금÷30으로 계산했습니다. 실제 지급액은 회사의 통상임금 산정과 고용센터 심사에 따라 달라질 수 있습니다.</div>
"""
    faq = [(f"월급 {k(m)}만원이면 출산휴가 급여는 얼마인가요?", f"우선지원대상기업이면 90일 {won(s90)}원, 대규모기업이면 {won(l90)}원입니다(세전, 통상임금 기준)."),
           ("출산휴가 급여 상한은 얼마인가요?", "고용보험 지급분은 30일당 220만원 한도입니다(2026년 기준). 90일이면 최대 660만원입니다."),
           ("대규모기업과 중소기업은 왜 다른가요?", "대규모기업은 최초 60일(다태아 75일)을 회사가 통상임금 전액으로 지급해 상한 없이 받고, 우선지원대상기업은 고용보험이 전 기간을 상한 안에서 지급합니다.")]
    write(path, layout(path, f"월급 {k(m)}만원 출산휴가 급여 — 90일 {man(s90)}만원~{man(l90)}만원 (2026)",
        f"월 통상임금 {k(m)}만원 출산전후휴가 급여. 중소기업 90일 {man(s90)}만원, 대규모기업 {man(l90)}만원, 다태아 120일 포함(고용보험 월 상한 220만원).",
        body, faq, [("홈", "/"), ("출산휴가 급여", "/maternity-leave/"), ("월급 %s만원" % k(m), path)]), "0.6")

def page_ml_hub():
    rows = [['<a href="/maternity-leave/%d/">%s만원</a>' % (v, k(v)), won(ml_small(v * 10000, 90)) + "원", won(ml_large(v * 10000, 90, 60)) + "원", won(ml_small(v * 10000, 120)) + "원", won(ml_large(v * 10000, 120, 75)) + "원"]
            for v in STEPS if v % 50 == 0]
    t = table(["월 통상임금", "중소기업 90일", "대규모기업 90일", "중소기업 120일(다태아)", "대규모기업 120일(다태아)"], rows, (1, 2, 3, 4))
    body = f"""
<div class="page-head"><h1>출산휴가 급여 계산 — 월급별 90일·120일 급여표 (2026)</h1><p>출산전후휴가 · 중소기업(우선지원대상기업)과 대규모기업 비교 · 월 상한 220만원</p></div>
<p class="lead"><b>출산전후휴가</b>는 90일(다태아 120일)이며 이 기간 급여는 통상임금 기준으로 지급됩니다. 중소기업(우선지원대상기업)은 고용보험이 전 기간을 월 220만원 한도로 주고, 대규모기업은 최초 60일을 회사가 통상임금 전액으로 줍니다. 월 통상임금 300만원이면 중소기업 {won(ml_small(3_000_000, 90))}원, 대규모기업 {won(ml_large(3_000_000, 90, 60))}원입니다. 월급을 눌러 자세히 확인하세요.</p>
{ad()}
{t}
<p class="note">{ML_NOTE}</p>
{chips([("육아휴직 급여", "/parental-leave/"), ("실업급여", "/unemployment/"), ("월급 실수령액", "/monthly/")])}
"""
    faq = [("출산휴가는 며칠인가요?", "90일(다태아 120일)이며 출산 후 45일(다태아 60일) 이상을 확보해야 합니다."),
           ("출산휴가 급여 상한은?", "고용보험 지급분은 30일당 220만원입니다(2026년 기준). 고용24에서 최신 금액을 확인하세요."),
           ("출산휴가 급여는 어디에 신청하나요?", "휴가 종료 후 12개월 이내에 고용센터에 신청합니다. 우선지원대상기업이 아닌 경우 회사가 지급한 60일분은 신청 대상에서 제외됩니다.")]
    write("/maternity-leave/", layout("/maternity-leave/", "출산휴가 급여 계산 — 월급별 90일 급여표 (2026)", "월 통상임금별 출산전후휴가 급여 표. 중소기업 90일과 대규모기업 90일, 다태아 120일과 고용보험 월 상한 220만원.",
        body, faq, [("홈", "/"), ("출산휴가 급여", "/maternity-leave/")], coupang=True), "0.9")

# ───────────────────────── 연차수당 ─────────────────────────
AL_DAYS = [1, 2, 3, 5, 7, 10, 12, 15, 17, 20, 25]
AL_HUB_DAYS = list(range(1, 26))

def hourly(w): return w / MH
def daily(w): return hourly(w) * 8
def al_pay(w, d): return daily(w) * d

def annual_days(years):         # 근속연수 → 법정 연차일수(1년 이상: 15일 + 3년부터 2년마다 1일, 최대 25일)
    return min(25, 15 + (years - 1) // 2)

def page_al(m):
    w = m * 10000; path = "/annual-leave/%d/" % m
    d1 = round(daily(w)); hr = round(hourly(w))
    rows = [["%d일" % d, won(al_pay(w, d)) + "원", '<a href="/annual-leave/days/%d/">미사용 %d일 월급별 표</a>' % (d, d) if d in AL_HUB_DAYS else ""] for d in AL_DAYS]
    t = table(["미사용 연차", "연차수당", ""], rows, (1,))
    ay = [(y, annual_days(y)) for y in (1, 2, 3, 5, 7, 9, 11, 15, 21)]
    t2 = table(["근속 연수", "법정 연차일수", "연차수당(전부 미사용 시)"], [["%d년차" % y if y > 1 else "1년 이상", "%d일" % d, won(al_pay(w, d)) + "원"] for y, d in ay], (1, 2))
    near = nb(STEPS_W, m)
    nt = table(["월 통상임금", "1일 연차수당", "5일", "10일", "15일"], [[('<a href="/annual-leave/%d/">%s만원</a>' % (v, k(v))) if v != m else "<b>%s만원</b>" % k(v), won(daily(v * 10000)) + "원", won(al_pay(v * 10000, 5)) + "원", won(al_pay(v * 10000, 10)) + "원", won(al_pay(v * 10000, 15)) + "원"] for v in near], (1, 2, 3, 4))
    lead = (f"<p class=\"lead\">월 통상임금 <b>{k(m)}만원</b>이면 통상시급은 약 <b>{won(hr)}원</b>(월 209시간 기준), 1일 통상임금은 <b>{won(d1)}원</b>이라 연차 1일을 쓰지 못하면 연차수당 {won(d1)}원, "
            f"15일이면 <b>{won(al_pay(w, 15))}원</b>을 받습니다. 연차수당은 쓰지 않은 연차일수 × 1일 통상임금입니다.</p>")
    body = f"""
<div class="page-head"><h1>월급 {k(m)}만원 연차수당 — 15일 {man(al_pay(w, 15))}만원 (2026)</h1><p>미사용 연차일수별 연차수당 · 근속 연수별 법정 연차</p></div>
{lead}
<div class="stat-row"><div class="stat"><small>통상시급</small><b>{won(hr)}원</b></div><div class="stat"><small>1일 통상임금</small><b>{won(d1)}원</b></div><div class="stat"><small>연차 15일</small><b>{won(al_pay(w, 15))}원</b></div></div>
{ad()}
<h2 class="group-title">🌴 미사용 연차일수별 연차수당</h2>
{t}
<h2 class="group-title">📆 근속 연수별 법정 연차일수</h2>
{t2}
<p class="note">1년 이상 근속하고 80% 이상 출근하면 15일이 발생하고, 3년 이상 근속하면 2년마다 1일씩 늘어 최대 25일입니다. 1년 미만은 개근한 달마다 1일씩 최대 11일입니다. 쓰지 않은 연차는 회사가 사용 시기를 미리 알려 사용을 촉진하지 않았다면 수당으로 받을 수 있습니다.</p>
<h2 class="group-title">📈 비슷한 월급의 연차수당</h2>
{nt}
{chips([("연차수당 계산 표", "/annual-leave/"), ("주휴수당", "/weekly-holiday/"), ("초과근무수당 %s만원" % k(m), "/overtime/%d/" % m), ("월급 %s만원 실수령액" % k(nearest_monthly(m)), "/monthly/%d/" % nearest_monthly(m))])}
<div class="note-box">통상시급은 월 통상임금 ÷ 209시간(주 40시간·주휴 포함), 1일 통상임금은 시급 × 8시간으로 계산했습니다. 통상임금에 포함되는 수당 범위와 소정근로시간에 따라 실제 금액은 달라질 수 있습니다.</div>
"""
    faq = [(f"월급 {k(m)}만원이면 연차수당은 하루에 얼마인가요?", f"1일 통상임금은 약 {won(d1)}원입니다(월 209시간 기준, 시급 {won(hr)}원 × 8시간)."),
           ("연차수당은 어떻게 계산하나요?", "연차수당 = 쓰지 않은 연차일수 × 1일 통상임금입니다. 1일 통상임금은 통상시급 × 8시간이고 통상시급은 월 통상임금 ÷ 209시간입니다."),
           ("연차는 몇 개부터 발생하나요?", "1년 이상 근속하고 출근율이 80% 이상이면 15일이 발생하고, 3년 이상부터 2년마다 1일씩 늘어 최대 25일입니다.")]
    write(path, layout(path, f"월급 {k(m)}만원 연차수당 — 1일 {won(d1)}원, 15일 {man(al_pay(w, 15))}만원 (2026)",
        f"월 통상임금 {k(m)}만원의 연차수당. 1일 {won(d1)}원, 5일 {man(al_pay(w, 5))}만원, 15일 {man(al_pay(w, 15))}만원과 근속 연수별 법정 연차일수.",
        body, faq, [("홈", "/"), ("연차수당", "/annual-leave/"), ("월급 %s만원" % k(m), path)]), "0.6")

def page_al_days(d):
    path = "/annual-leave/days/%d/" % d
    ms = [150, 200, 250, 300, 350, 400, 450, 500, 550, 600]
    rows = [['<a href="/annual-leave/%d/">%s만원</a>' % (v, k(v)), won(hourly(v * 10000)) + "원", won(daily(v * 10000)) + "원", won(al_pay(v * 10000, d)) + "원"] for v in ms]
    t = table(["월 통상임금", "통상시급", "1일 통상임금", "연차수당 (%d일)" % d], rows, (1, 2, 3))
    body = f"""
<div class="page-head"><h1>연차 {d}일 미사용 연차수당 — 월급별 계산 (2026)</h1><p>미사용 연차 {d}일의 수당을 월 통상임금별로 계산</p></div>
<p class="lead">쓰지 못한 연차가 <b>{d}일</b>이면 월 통상임금 300만원 기준 연차수당은 <b>{won(al_pay(3_000_000, d))}원</b>, 400만원이면 {won(al_pay(4_000_000, d))}원입니다. 연차수당은 미사용 일수에 1일 통상임금(통상시급 × 8시간)을 곱합니다.</p>
{ad()}
{t}
{chips([("연차 %d일" % x, "/annual-leave/days/%d/" % x) for x in (1, 3, 5, 7, 10, 12, 15, 20, 25) if x != d] + [("연차수당 계산 표", "/annual-leave/")])}
<div class="note-box">통상시급 = 월 통상임금 ÷ 209시간, 1일 통상임금 = 통상시급 × 8시간. 통상임금의 범위와 소정근로시간에 따라 실제 금액은 달라질 수 있습니다.</div>
"""
    faq = [(f"연차 {d}일 수당은 얼마인가요?", f"월 통상임금 300만원이면 {won(al_pay(3_000_000, d))}원입니다."), ("연차를 못 쓰면 돈으로 받을 수 있나요?", "회사가 사용 촉진 절차를 하지 않았다면 쓰지 않은 연차는 수당으로 받을 수 있습니다.")]
    write(path, layout(path, f"연차 {d}일 연차수당 — 월급 300만원이면 {won(al_pay(3_000_000, d))}원 (2026)",
        f"미사용 연차 {d}일의 연차수당을 월급별로 계산. 300만원 {won(al_pay(3_000_000, d))}원, 400만원 {won(al_pay(4_000_000, d))}원.", body, faq,
        [("홈", "/"), ("연차수당", "/annual-leave/"), ("연차 %d일" % d, path)]), "0.5")

def page_al_hub():
    rows = [['<a href="/annual-leave/%d/">%s만원</a>' % (v, k(v)), won(hourly(v * 10000)) + "원", won(daily(v * 10000)) + "원", won(al_pay(v * 10000, 5)) + "원", won(al_pay(v * 10000, 10)) + "원", won(al_pay(v * 10000, 15)) + "원"]
            for v in STEPS_W if v % 50 == 0]
    t = table(["월 통상임금", "통상시급", "1일 통상임금", "5일", "10일", "15일"], rows, (1, 2, 3, 4, 5))
    body = f"""
<div class="page-head"><h1>연차수당 계산 — 월급·미사용 일수별 표 (2026)</h1><p>1일 통상임금 · 법정 연차일수 · 근속 연수별 연차</p></div>
<p class="lead"><b>연차수당</b>은 쓰지 않은 연차일수에 1일 통상임금을 곱해 계산합니다. 월 통상임금 300만원이면 통상시급 약 {won(hourly(3_000_000))}원, 1일 통상임금 약 {won(daily(3_000_000))}원이라 연차 15일을 모두 못 쓰면 {won(al_pay(3_000_000, 15))}원을 받습니다. 월급을 누르면 일수별 연차수당과 근속 연수별 법정 연차가 나옵니다.</p>
{ad()}
{t}
{chips([("미사용 %d일" % x, "/annual-leave/days/%d/" % x) for x in (1, 3, 5, 7, 10, 12, 15, 20, 25)] + [("주휴수당", "/weekly-holiday/"), ("퇴직금", "/severance/")])}
"""
    faq = [("연차수당 계산식은?", "연차수당 = 미사용 연차일수 × 1일 통상임금. 1일 통상임금 = 통상시급(월 통상임금 ÷ 209) × 8시간입니다."),
           ("연차는 1년에 며칠 생기나요?", "1년 이상 근속하고 80% 이상 출근하면 15일, 3년부터 2년마다 1일씩 늘어 최대 25일입니다. 1년 미만은 개근한 달마다 1일(최대 11일)입니다."),
           ("연차를 퇴사할 때 정산해 주나요?", "퇴사 시 남은 연차는 수당으로 정산해야 하며 회사가 사용 촉진을 적법하게 했다면 지급 의무가 없습니다.")]
    write("/annual-leave/", layout("/annual-leave/", "연차수당 계산 — 월급·미사용 일수별 표 (2026)", "월 통상임금별 연차수당 표. 월급 300만원 1일 통상임금과 연차 5일·10일·15일 수당, 근속 연수별 법정 연차일수.",
        body, faq, [("홈", "/"), ("연차수당", "/annual-leave/")], coupang=True), "0.9")

# ───────────────────────── 연장·야간 근로수당 ─────────────────────────
OT_HOURS = [10, 20, 30, 40, 52]          # 월 연장근로 시간(주 12시간 한도 ≈ 월 52시간)

def ot_ext(w, h): return hourly(w) * 1.5 * h                # 연장근로: 통상임금의 150%
def ot_night_only(w, h): return hourly(w) * 0.5 * h         # 소정근로 중 야간(22~06시): 가산분 50%
def ot_ext_night(w, h): return hourly(w) * 2.0 * h          # 연장+야간: 200%

def page_ot(m):
    w = m * 10000; path = "/overtime/%d/" % m; hr = round(hourly(w))
    rows = [["연장근로 %d시간" % h, won(ot_ext(w, h)) + "원", "통상시급 × 1.5 × %d시간" % h] for h in OT_HOURS]
    t = table(["월 연장근로", "연장근로수당", "계산"], rows, (1,))
    t2 = table(["구분", "배율", "1시간당", "10시간"], [
        ["연장근로(1일 8시간·주 40시간 초과)", "150%", won(hourly(w) * 1.5) + "원", won(ot_ext(w, 10)) + "원"],
        ["야간근로(22~06시, 소정근로 중 가산분)", "50% 가산", won(hourly(w) * 0.5) + "원", won(ot_night_only(w, 10)) + "원"],
        ["연장 + 야간 겹칠 때", "200%", won(hourly(w) * 2.0) + "원", won(ot_ext_night(w, 10)) + "원"]], (2, 3))
    near = nb(STEPS_W, m)
    nt = table(["월 통상임금", "통상시급", "연장 1시간", "연장 20시간", "연장 52시간"], [[('<a href="/overtime/%d/">%s만원</a>' % (v, k(v))) if v != m else "<b>%s만원</b>" % k(v), won(hourly(v * 10000)) + "원", won(hourly(v * 10000) * 1.5) + "원", won(ot_ext(v * 10000, 20)) + "원", won(ot_ext(v * 10000, 52)) + "원"] for v in near], (1, 2, 3, 4))
    lead = (f"<p class=\"lead\">월 통상임금 <b>{k(m)}만원</b>이면 통상시급은 약 <b>{won(hr)}원</b>(월 209시간 기준)이고 연장근로 1시간당 <b>{won(hourly(w) * 1.5)}원</b>(150%)을 받습니다. "
            f"한 달에 연장근로를 20시간 하면 <b>{won(ot_ext(w, 20))}원</b>, 주 12시간 한도에 가까운 52시간이면 {won(ot_ext(w, 52))}원입니다. 야간근로가 겹치면 200%입니다.</p>")
    body = f"""
<div class="page-head"><h1>월급 {k(m)}만원 연장근로수당 — 20시간 {man(ot_ext(w, 20))}만원 (2026)</h1><p>연장·야간 근로수당 · 월 연장근로 시간별 계산</p></div>
{lead}
<div class="stat-row"><div class="stat"><small>통상시급</small><b>{won(hr)}원</b></div><div class="stat"><small>연장 1시간</small><b>{won(hourly(w) * 1.5)}원</b></div><div class="stat"><small>연장 20시간</small><b>{won(ot_ext(w, 20))}원</b></div></div>
{ad()}
<h2 class="group-title">⏰ 월 연장근로 시간별 수당</h2>
{t}
<h2 class="group-title">🌙 연장·야간 가산 비교 (10시간 기준)</h2>
{t2}
<p class="note">연장근로수당은 1일 8시간·1주 40시간을 넘는 근로에 통상임금의 150%를 줍니다. 야간근로(오후 10시~오전 6시)는 소정근로 시간에 해당하면 50%를 더하고 연장근로와 겹치면 200%가 됩니다. 5인 미만 사업장에는 가산수당 규정이 적용되지 않습니다. 연장근로는 주 12시간(월 약 52시간)을 넘길 수 없습니다.</p>
<h2 class="group-title">📈 비슷한 월급의 연장근로수당</h2>
{nt}
{chips([("초과근무수당 계산 표", "/overtime/"), ("연차수당 %s만원" % k(m), "/annual-leave/%d/" % m), ("주휴수당", "/weekly-holiday/"), ("월급 %s만원 실수령액" % k(nearest_monthly(m)), "/monthly/%d/" % nearest_monthly(m))])}
<div class="note-box">통상시급은 월 통상임금 ÷ 209시간으로 계산했습니다. 포괄임금제 계약이거나 통상임금에 포함되는 수당 범위가 다르면 실제 금액이 달라질 수 있습니다. 휴일근로 가산(8시간 이내 50%, 초과 100%)은 이 표에 포함하지 않았습니다.</div>
"""
    faq = [(f"월급 {k(m)}만원이면 연장근로 1시간 수당은 얼마인가요?", f"통상시급 약 {won(hr)}원의 150%인 {won(hourly(w) * 1.5)}원입니다."),
           ("연장근로수당 계산식은?", "연장근로수당 = 통상시급 × 1.5 × 연장근로 시간. 통상시급 = 월 통상임금 ÷ 209시간입니다."),
           ("야간근로수당은 얼마를 더 주나요?", "오후 10시부터 오전 6시 사이 근로는 통상임금의 50%를 더 받고, 연장근로와 겹치면 200%가 됩니다.")]
    write(path, layout(path, f"월급 {k(m)}만원 연장근로수당 — 1시간 {won(hourly(w) * 1.5)}원, 20시간 {man(ot_ext(w, 20))}만원 (2026)",
        f"월 통상임금 {k(m)}만원의 연장·야간 근로수당. 연장 1시간 {won(hourly(w) * 1.5)}원, 월 20시간 {man(ot_ext(w, 20))}만원, 52시간 {man(ot_ext(w, 52))}만원.",
        body, faq, [("홈", "/"), ("초과근무수당", "/overtime/"), ("월급 %s만원" % k(m), path)]), "0.6")

def page_ot_hub():
    rows = [['<a href="/overtime/%d/">%s만원</a>' % (v, k(v)), won(hourly(v * 10000)) + "원", won(hourly(v * 10000) * 1.5) + "원", won(ot_ext(v * 10000, 20)) + "원", won(ot_ext(v * 10000, 52)) + "원"]
            for v in STEPS_W if v % 50 == 0]
    t = table(["월 통상임금", "통상시급", "연장 1시간(150%)", "월 20시간", "월 52시간"], rows, (1, 2, 3, 4))
    body = f"""
<div class="page-head"><h1>연장근로수당·야간수당 계산 — 월급별 표 (2026)</h1><p>초과근무수당 · 150% 가산 · 야간 200% · 월 52시간</p></div>
<p class="lead"><b>연장근로수당</b>은 하루 8시간·주 40시간을 넘겨 일한 시간에 통상시급의 150%를 주는 수당입니다. 월 통상임금 300만원이면 통상시급이 약 {won(hourly(3_000_000))}원이라 연장 1시간에 {won(hourly(3_000_000) * 1.5)}원, 월 20시간이면 {won(ot_ext(3_000_000, 20))}원입니다. 야간근로가 겹치면 200%입니다. 월급을 누르면 시간별 수당이 나옵니다.</p>
{ad()}
{t}
{chips([("연차수당", "/annual-leave/"), ("주휴수당", "/weekly-holiday/"), ("최저임금", "/minimum-wage/"), ("월급 실수령액", "/monthly/")])}
"""
    faq = [("연장근로수당은 어떻게 계산하나요?", "통상시급 × 1.5 × 연장근로 시간입니다. 통상시급은 월 통상임금을 월 소정근로시간(주 40시간이면 209시간)으로 나눈 값입니다."),
           ("연장근로는 한 주에 몇 시간까지인가요?", "합의하더라도 1주 12시간을 넘길 수 없습니다. 월로 환산하면 약 52시간입니다."),
           ("5인 미만 사업장도 연장수당을 받나요?", "5인 미만 사업장에는 연장·야간·휴일근로 가산수당 규정이 적용되지 않아 통상임금 100%만 받을 수 있습니다.")]
    write("/overtime/", layout("/overtime/", "연장근로수당·야간수당 계산 — 월급별 초과근무수당 표 (2026)", "월 통상임금별 연장근로수당(150%)과 야간근로 가산 표. 월급 300만원 연장 1시간 수당과 월 20시간·52시간 수당.",
        body, faq, [("홈", "/"), ("초과근무수당", "/overtime/")], coupang=True), "0.9")

def all_pages():
    n0 = len(WRITTEN)
    for m in STEPS: page_pl(m); page_ml(m)
    page_pl_hub(); page_ml_hub()
    for m in STEPS_W: page_al(m); page_ot(m)
    for d in AL_HUB_DAYS: page_al_days(d)
    page_al_hub(); page_ot_hub()
    return len(WRITTEN) - n0

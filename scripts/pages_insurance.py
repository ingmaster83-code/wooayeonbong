# -*- coding: utf-8 -*-
"""우아연봉 확장 3: 월급별 4대보험료(근로자·사업주 부담)와 사업주 총 인건비. build_site.main() 에서 호출.
요율(2026, salary.py RATES 와 동일): 국민연금 4.75%(노사 각, 기준소득월액 상한 6,590,000원) / 건강보험 3.595%(노사 각) /
장기요양 = 건강보험료 x 13.14%(노사 각 절반 → 근로자 건보료의 13.14%) / 고용보험 실업급여 0.9%(노사 각) +
사업주만 부담하는 고용안정·직업능력개발 0.25%(근로자 150인 미만 기준; 규모별 0.25~0.85%) / 산재보험은 업종별 요율이 달라 제외.
보수는 salary.py 와 같이 월급에서 비과세 식대 20만원을 뺀 금액을 기준으로 한다."""
from common import *
from pages_labor import table, chips, k
import salary as S

R = S.RATES
EMP_EXTRA = 0.0025                                 # 고용안정·직업능력개발(150인 미만, 사업주만)
STEPS = sorted(set(list(range(150, 1001, 10)) + list(range(1050, 3001, 50))))
f10 = S.f10

def calc(m_man):
    pay = m_man * 10000
    c = S.from_monthly(pay)
    base = pay - min(S.MEAL, pay)
    er_pension = c["pension"]; er_health = c["health"]; er_ltc = c["ltc"]
    er_emp = f10(base * (R["emp"] + EMP_EXTRA))
    er_total = er_pension + er_health + er_ltc + er_emp
    return dict(pay=pay, base=base, ee=c["insurance"], pension=c["pension"], health=c["health"], ltc=c["ltc"], emp=c["emp"],
                er_pension=er_pension, er_health=er_health, er_ltc=er_ltc, er_emp=er_emp, er=er_total,
                labor=pay + er_total, labor_ret=pay + er_total + round(pay / 12), net=c["net"], rate=c["insurance"] / pay)

def nb(v, kk=3):
    i = STEPS.index(v); return STEPS[max(0, i - kk): i + kk + 1]

NOTE = ("2026년 요율 기준 추정입니다: 국민연금 4.75%(상한 기준소득월액 659만원), 건강보험 3.595%, 장기요양보험은 건강보험료의 13.14%, 고용보험 0.9%(사업주는 고용안정·직업능력개발 0.25% 추가, 근로자 150인 미만 기준). "
        "비과세 식대 월 20만원을 제외한 금액을 보수로 계산했고 10원 미만은 절사했습니다. 산재보험료는 업종별 요율이 달라 사업주 부담에서 제외했습니다. 실제 고지액은 국민연금공단·건강보험공단·근로복지공단 고지서로 확인하세요.")

def page(m):
    c = calc(m); path = "/insurance/%d/" % m
    ee = table(["보험", "근로자 부담", "사업주 부담"], [
        ["국민연금 4.75%", won(c["pension"]) + "원", won(c["er_pension"]) + "원"],
        ["건강보험 3.595%", won(c["health"]) + "원", won(c["er_health"]) + "원"],
        ["장기요양보험", won(c["ltc"]) + "원", won(c["er_ltc"]) + "원"],
        ["고용보험", won(c["emp"]) + "원 (0.9%)", won(c["er_emp"]) + "원 (1.15%)"],
        ["<b>합계</b>", "<b>%s원</b>" % won(c["ee"]), "<b>%s원</b>" % won(c["er"])]], (1, 2))
    nt = table(["월급", "근로자 부담", "사업주 부담", "사업주 총 인건비"], [
        [('<a href="/insurance/%d/">%s만원</a>' % (v, k(v))) if v != m else "<b>%s만원</b>" % k(v), won(calc(v)["ee"]) + "원", won(calc(v)["er"]) + "원", won(calc(v)["labor"]) + "원"] for v in nb(m)], (1, 2, 3))
    cap = "국민연금은 기준소득월액 상한(659만원)이 적용돼 월급이 더 올라도 연금 보험료는 같습니다. " if c["base"] > S.RATES["pension_cap"] else ""
    chips_ = [("4대보험 요율·표", "/insurance/"), ("월급 %s만원 실수령액" % k(m), "/monthly/%d/" % m if m in S_MONTHLY else "/monthly/")]
    chips_ += [("퇴직금 계산", "/severance/"), ("실업급여", "/unemployment/")]
    lead = (f"<p class=\"lead\">월급 <b>{k(m)}만원</b>(세전)의 4대보험료는 근로자가 월 <b>{won(c['ee'])}원</b>(월급의 {c['rate'] * 100:.1f}%), 사업주가 월 <b>{won(c['er'])}원</b>을 부담합니다. "
            f"{cap}사업주 입장의 월 총 인건비는 <b>{won(c['labor'])}원</b>(월급 + 사업주 4대보험, 산재 제외)입니다.</p>")
    body = f"""
<div class="page-head"><h1>월급 {k(m)}만원 4대보험료 — 근로자 {man(c['ee'])}만원 · 사업주 {man(c['er'])}만원 (2026)</h1><p>국민연금·건강보험·장기요양·고용보험 · 근로자/사업주 부담</p></div>
{lead}
<div class="stat-row"><div class="stat"><small>근로자 부담(월)</small><b>{won(c['ee'])}원</b></div><div class="stat"><small>사업주 부담(월)</small><b>{won(c['er'])}원</b></div><div class="stat"><small>사업주 총 인건비(월)</small><b>{won(c['labor'])}원</b></div></div>
{ad()}
<h2 class="group-title">🧾 보험별 부담액 (월)</h2>
{ee}
<p class="note">연 환산: 근로자 {won(c['ee'] * 12)}원, 사업주 {won(c['er'] * 12)}원. 퇴직금 적립(월급의 1/12 = {won(round(c['pay'] / 12))}원)까지 더하면 사업주 월 인건비는 약 {won(c['labor_ret'])}원입니다.</p>
<h2 class="group-title">📈 비슷한 월급과 비교</h2>
{nt}
{chips(chips_)}
<div class="note-box">{NOTE}</div>
"""
    faq = [(f"월급 {k(m)}만원이면 4대보험료는 얼마인가요?", f"근로자 부담은 월 {won(c['ee'])}원(국민연금 {won(c['pension'])}원, 건강보험 {won(c['health'])}원, 장기요양 {won(c['ltc'])}원, 고용보험 {won(c['emp'])}원)이고 사업주도 월 {won(c['er'])}원을 부담합니다."),
           ("사업주는 4대보험을 얼마나 더 내나요?", f"월급 {k(m)}만원 기준 사업주 부담은 월 {won(c['er'])}원이며 산재보험(업종별 요율)은 별도입니다."),
           ("4대보험료는 왜 월급의 같은 비율이 아닌가요?", "국민연금은 기준소득월액 상한이 있고 건강보험·장기요양은 보수 비례, 고용보험은 근로자 0.9%에 사업주 추가 요율이 붙기 때문입니다.")]
    write(path, layout(path, f"월급 {k(m)}만원 4대보험료 — 근로자 {man(c['ee'])}만원·사업주 {man(c['er'])}만원 (2026)",
        f"월급 {k(m)}만원 4대보험료 2026: 근로자 월 {won(c['ee'])}원, 사업주 월 {won(c['er'])}원, 사업주 총 인건비 {won(c['labor'])}원. 국민연금·건강보험·장기요양·고용보험 항목별 금액.",
        body, faq, [("홈", "/"), ("4대보험료", "/insurance/"), ("월급 %s만원" % k(m), path)]), "0.6")

def hub():
    rows = [['<a href="/insurance/%d/">%s만원</a>' % (v, k(v)), won(calc(v)["ee"]) + "원", won(calc(v)["er"]) + "원", won(calc(v)["labor"]) + "원"] for v in STEPS if v % 50 == 0 or v < 300]
    rt = table(["보험", "근로자", "사업주"], [["국민연금", "4.75%", "4.75%"], ["건강보험", "3.595%", "3.595%"], ["장기요양", "건보료의 13.14%", "건보료의 13.14%"], ["고용보험", "0.9%", "0.9% + 0.25%(150인 미만)"], ["산재보험", "없음", "업종별 요율(별도)"]])
    body = f"""
<div class="page-head"><h1>4대보험료 계산 — 월급별 근로자·사업주 부담 (2026)</h1><p>국민연금·건강보험·장기요양·고용보험 · 월급 150만~3,000만원</p></div>
<p class="lead">월급(세전)을 정하면 <b>4대보험료</b>를 근로자와 사업주가 각각 얼마씩 내는지 알 수 있습니다. 월급을 눌러 보험별 금액과 사업주 총 인건비를 확인하세요.</p>
{ad()}
<h2 class="group-title">📋 2026 요율</h2>
{rt}
<h2 class="group-title">💰 월급별 4대보험료</h2>
{table(["월급(세전)", "근로자 부담", "사업주 부담", "사업주 총 인건비"], rows, (1, 2, 3))}
{chips([("월급 실수령액", "/monthly/"), ("연봉 실수령액", "/salary/"), ("퇴직금", "/severance/"), ("최저임금", "/minimum-wage/")])}
<div class="note-box">{NOTE}</div>
"""
    faq = [("2026년 4대보험 근로자 부담 요율은?", "국민연금 4.75%, 건강보험 3.595%, 장기요양 건강보험료의 13.14%, 고용보험 0.9%입니다."),
           ("사업주는 무엇을 더 내나요?", "근로자와 같은 요율에 더해 고용안정·직업능력개발 요율(150인 미만 0.25%)과 업종별 산재보험료를 부담합니다."),
           ("국민연금 상한이 있나요?", "있습니다. 기준소득월액 상한이 적용돼 일정 월급 이상은 국민연금 보험료가 더 늘지 않습니다.")]
    write("/insurance/", layout("/insurance/", "4대보험료 계산 — 월급별 근로자·사업주 부담 (2026)", "월급별 4대보험료(국민연금·건강보험·장기요양·고용보험) 근로자·사업주 부담액과 사업주 총 인건비 표 (2026 요율).",
        body, faq, [("홈", "/"), ("4대보험료", "/insurance/")], coupang=True), "0.9")

S_MONTHLY = set()
def all_pages():
    global S_MONTHLY
    import build_site
    S_MONTHLY = set(build_site.MONTHLY_STEPS)
    n0 = len(WRITTEN)
    for m in STEPS: page(m)
    hub()
    return len(WRITTEN) - n0

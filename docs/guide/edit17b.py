"""실습가이드 v1.7 독학 보강: 읽는 순서, 작성형 Week의 좋은 답의 조건, Week13 혼자 할 때.
사용: python3 edit17b.py <document.xml>   (edit17.py 다음, add_figs.py 전에 실행)
"""
import re, sys, html
P = sys.argv[1]
x = open(P, encoding='utf-8').read()
head, body = x[:x.index('<w:body>')], x[x.index('<w:body>'):]
LANG = '<w:lang w:eastAsia="ko-KR"/>'
def t(s): return f'<w:t xml:space="preserve">{html.escape(s, quote=False)}</w:t>'
def para(text, style=None, bold_prefix=None):
    ppr = f'<w:pPr>{f"<w:pStyle w:val=\"{style}\"/>" if style else ""}<w:rPr>{LANG}</w:rPr></w:pPr>'
    r = f'<w:r><w:rPr><w:b/>{LANG}</w:rPr>{t(bold_prefix)}</w:r>' if bold_prefix else ''
    r += f'<w:r><w:rPr>{"" if style else "<w:b w:val=\"0\"/>"}{LANG}</w:rPr>{t(text)}</w:r>'
    return f'<w:p>{ppr}{r}</w:p>'

ORDER = [
    para('이 가이드와 함께 쓰는 자료', '21'),
    para('교재를 사서 혼자 공부하는 독자도 아래 순서로 자료를 받아 실습할 수 있다. 자료는 모두 교재 자료실(도서출판 홍릉 누리집)과 실습실 저장소 github.com/homyungkim/aisec-lab 의 Releases 페이지에 있다.'),
    para('AISecLab-Setup-2027.1.exe와 『AISec Lab 실습 안내서』를 받아 실습실을 설치한다(이 가이드 1절 방법 A). 설치 프로그램을 쓸 수 없으면 학생용 실습 패키지(ZIP)를 받아 방법 B로 준비한다.', bold_prefix='① 설치: '),
    para('이 가이드의 Week별 ‘단계별 수행 방법’을 따라 실습한다. 각 Week 폴더의 README_FIRST.txt에도 같은 순서와 제출 파일이 있다.', bold_prefix='② 실습: '),
    para('실행형 Week는 교재 장말 연습문제의 [실습 연계] 문항에 나온 수치와 자기 결과를 견줘 본다. 소수 둘째 자리 차이는 정상이다. 작성형 Week(01·02·04·11·12)는 Week마다 있는 ‘스스로 점검하는 좋은 답의 조건’으로 점검한다.', bold_prefix='③ 확인: '),
    para('설치·실행 문제는 『AISec Lab 실습 안내서』 6절, 실습 내용의 오류는 이 가이드 2절과 각 Week의 ‘결과가 예상과 다를 때’를 본다.', bold_prefix='④ 막힐 때: '),
]

GOOD = {
 '01': ['자산이 데이터(검색 문서·대화 기록), 모델·프롬프트, 도구와 API 자격증명, 로그·감사 증적, 사람과 운영 절차 가운데 여러 종류에 걸쳐 있다.',
        '보호 목표 점수마다 왜 그 값인지 한 줄 근거가 있고, 모든 자산이 3점이 아니라 우선순위가 실제로 갈린다.',
        '신뢰 경계가 데이터나 명령이 다른 주체·권한으로 넘어가는 지점(사용자 입력 → 앱, 검색 문서 → LLM 컨텍스트, LLM → 도구 등)에 그어져 있다.',
        '경계마다 적은 검증 방법이 그 경계를 넘는 데이터에 실제로 적용할 수 있는 통제다(‘보안 강화’처럼 막연하지 않다).',
        '가장 위험한 경계로 고른 곳이 자산 등록부의 보호 우선순위와 맞는다.'],
 '02': ['세 사슬의 공격자가 동기·권한·접근 지점에서 실제로 다르다.',
        '사슬의 단계가 시간 순서로 이어지고, 앞 단계의 결과가 다음 단계의 전제가 된다.',
        '기법 ID를 카드나 ATLAS 누리집에서 확인했고, 기준 판과 확인 날짜를 적었다.',
        'observable_log에 어느 시스템의 어떤 기록이 남는지 구체적으로 적었고, 탐지가 어려운 단계를 숨기지 않았다.',
        '통제가 예방·탐지·대응으로 나뉘고, 탐지 통제가 앞에서 적은 로그를 근거로 한다.'],
 '04': ['요구사항마다 조건–통제 동작–합격 기준이 있고, 합격 기준이 숫자·로그·화면처럼 관찰 가능하다(‘안전해야 한다’ 같은 표현이 없다).',
        '다른 사람이 증거만 보고 합격·불합격을 판정할 수 있다(교차 점검으로 확인한다. 혼자라면 하루 뒤 다시 읽고 판정해 본다).',
        '다섯 요구사항이 서로 다른 자산·경계를 다루며, Week01의 asset_id·boundary_id와 연결된다.',
        '시험 방법이 이 패키지나 모의 환경에서 실제로 해 볼 수 있는 것이다.'],
 '11': ['risk_path 한 문장에 자산–위협/실패–노출–AI 행동–피해가 모두 들어 있다.',
        '가능성·영향 점수의 근거로 앞 주차 실습 결과 파일을 적었다.',
        'R0는 가능성×영향 그대로이고, 자율성·가역성·탐지 가능성·확산성은 점수를 바꾸지 않고 상향 근거로만 적었다.',
        '잔여 위험이 기존 통제를 적용한 뒤의 위험으로 설명되고 처리 전략과 맞는다(예: 수용이면 수용 근거와 위험 소유자).',
        '중단 기준과 재평가 조건이 관찰 가능한 사건이나 지표로 적혀 있다.'],
 '12': ['통제마다 소유자와 최종 승인자가 서로 다른 역할이고, 검토 주기가 있다.',
        'evidence_id가 앞 주차의 실제 파일명과 같아 증거를 바로 찾을 수 있다.',
        '추적 사슬 한 행이 자산부터 잔여 위험까지 끊기지 않거나, 끊긴 곳이 gap_note에 이유와 함께 있다.',
        'control_id가 교재 부록 C의 C-* ID를 따른다.'],
}
SOLO = [
    para('혼자 공부할 때', '21'),
    para('종합 설계 프로젝트는 2~4인 팀 과제지만 혼자서도 기본 주제(학사 상담 RAG 에이전트)로 할 수 있다. 앞 주차 결과를 그대로 이어 쓰므로 새 코드나 데이터는 필요 없다. 다음처럼 범위를 줄인다.'),
    para('□ 핵심 업무 흐름 1개, 고위험 시나리오 2개(예: Week05 인젝션·유출, Week07 메일 유래 외부 발송)로 시작하고, 여유가 있으면 3개로 늘린다.', 'a0'),
    para('□ 변형 조건 재시험은 1회(예: Week07 정책 JSON의 누적 결제 한도 하나만 바꿔 다시 판정)로 한다.', 'a0'),
    para('□ 테이블톱은 역할(사고 지휘·기술 대응·개인정보·커뮤니케이션)을 차례로 바꿔 가며 혼자 결정을 기록하고, 다른 역할이 반대할 만한 점을 한 줄씩 적는다.', 'a0'),
    para('□ 상호 검토 대신 final_submission_checklist.txt와 final_project_rubric.csv의 항목별 배점으로 스스로 채점한다.', 'a0'),
]

items = [m.group(0) for m in re.finditer(r'<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>', body, re.S)]
first = re.search(r'<w:p[ >]|<w:tbl>', body).start()
last = [m for m in re.finditer(r'<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>', body, re.S)][-1].end()
def text_of(p): return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
def style_of(p):
    m = re.search(r'<w:pStyle w:val="([^"]+)"', p); return m.group(1) if m else ''
out, week, log = [], None, []
for i, p in enumerate(items):
    st, tx = style_of(p), text_of(p)
    if st == 'WeekTitle':
        m = re.search(r'Week(\d\d)', tx); week = m.group(1) if m else None
    if st == '1' and tx.startswith('1. 가장 먼저 해야 할 일'):
        out += ORDER; log.append('읽는 순서')
    if st == '21' and tx == '정상 완료 기준' and week in GOOD:
        out.append(para('스스로 점검하는 좋은 답의 조건', '21'))
        out += [para('□ ' + g, 'a0') for g in GOOD.pop(week)]
        log.append(f'Week{week} 좋은 답')
    if st == '21' and tx == '단계별 수행 방법' and week == '13' and SOLO:
        out += SOLO; SOLO = []; log.append('Week13 혼자')
    out.append(p)
x = head + body[:first] + ''.join(out) + body[last:]
open(P, 'w', encoding='utf-8').write(x)
print('\n'.join(log))

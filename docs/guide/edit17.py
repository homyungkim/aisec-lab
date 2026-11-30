"""실습가이드 v1.6 → v1.7 본문 수정(AISec Lab 방법 A 추가). 그림은 add_figs.py가 넣는다.
사용: python3 edit17.py u/word/document.xml
"""
import re, sys, html

P = sys.argv[1]
x = open(P, encoding='utf-8').read()
head, body = x[:x.index('<w:body>')], x[x.index('<w:body>'):]
log = []

def esc(s): return html.escape(s, quote=False)
def t(s): return f'<w:t xml:space="preserve">{esc(s)}</w:t>'
LANG = '<w:lang w:eastAsia="ko-KR"/>'
def para(text, style=None, bold_prefix=None):
    ppr = f'<w:pPr>{f"<w:pStyle w:val=\"{style}\"/>" if style else ""}<w:rPr>{LANG}</w:rPr></w:pPr>'
    runs = ''
    if bold_prefix:
        runs += f'<w:r><w:rPr><w:b/>{LANG}</w:rPr>{t(bold_prefix)}</w:r>'
    runs += f'<w:r><w:rPr>{"" if style else "<w:b w:val=\"0\"/>"}{LANG}</w:rPr>{t(text)}</w:r>'
    return f'<w:p>{ppr}{runs}</w:p>'
def code(text):
    return ('<w:p><w:pPr><w:pStyle w:val="CodeBlock"/><w:spacing w:after="0"/></w:pPr>'
            f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="15"/></w:rPr>{t(text)}</w:r></w:p>')

blocks = [m for m in re.finditer(r'<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>', body, re.S)]
items = [m.group(0) for m in blocks]
def text_of(p): return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
def style_of(p):
    m = re.search(r'<w:pStyle w:val="([^"]+)"', p); return m.group(1) if m else ''

def set_text(p, new):
    """문단의 첫 <w:t>에 새 글을 넣고 나머지 <w:t>는 비운다."""
    first = [True]
    def rep(m):
        if first[0]:
            first[0] = False
            return t(new)
        return '<w:t></w:t>'
    return re.sub(r'<w:t[^>]*>[^<]*</w:t>', rep, p)

out = []
week = None
in_run_cmd = False
for i, p in enumerate(items):
    st, tx = style_of(p), text_of(p)

    # 0) 첫 쪽 요약표: 기본 환경
    if i == 3 and p.startswith('<w:tbl'):
        p = p.replace('>.venv-ml (Week03)<', '>방법 A: 필요 없음 · 방법 B: .venv-ml (Week03)<', 1)
        p = re.sub(r'(<w:t[^>]*>)\.venv(</w:t>)', r'\1방법 A: AISec Lab 설치 프로그램(권장) · 방법 B: .venv\2', p, count=1)
        p = p.replace('>Windows 10/11<', '>Windows 10 22H2 이상/11(방법 A는 x64)<', 1)
        log.append('요약표 기본 환경')

    if st == 'WeekTitle':
        m = re.search(r'Week(\d\d)', tx); week = m.group(1) if m else None
    # 1) Week 표의 활성 환경 칸
    if p.startswith('<w:tbl') and '활성 환경' in p:
        def add_env(m):
            cell = m.group(2)
            cell = re.sub(r'(</w:t>)(?!.*</w:t>)', '</w:t></w:r><w:r>' + f'<w:rPr>{LANG}</w:rPr>' + t(' · 방법 A: AISec Lab 터미널(활성화 불필요)'), cell, count=1, flags=re.S)
            return m.group(1) + cell + m.group(3)
        p2 = re.sub(r'(활성 환경</w:t>.*?</w:tc>\s*<w:tc>)(.*?)(</w:tc>)', add_env, p, count=1, flags=re.S)
        if p2 != p: log.append(f'Week{week} 활성 환경'); p = p2

    # 2) 시작 전 체크
    if tx == '□ 실습 패키지의 압축을 풀었다.':
        p = set_text(p, '□ AISec Lab 터미널을 열었다(방법 A) 또는 실습 패키지의 압축을 풀었다(방법 B).')
    if tx == '□ 필요한 가상환경이 활성화되어 있다.':
        p = set_text(p, '□ (방법 B만) 필요한 가상환경이 활성화되어 있다.')

    # 3) 실행 명령: 방법 B 표시 + 방법 A 명령 추가
    if st == '21' and tx == '실행 명령':
        out.append(p); out.append(para('', bold_prefix='방법 B(명령 프롬프트)'))
        in_run_cmd = True; continue
    if in_run_cmd and st != 'CodeBlock':
        out.append(para('', bold_prefix='방법 A(AISec Lab 터미널)'))
        out.append(code(f'aisec week {week}'))
        out.append(code('python student_lab.py'))
        in_run_cmd = False; log.append(f'Week{week} 실행 명령')

    # 4) 1단계 환경 활성화 본문
    if i > 0 and style_of(items[i-1]) == 'StepHeading' and re.search(r'1단계\. .*환경 활성화', text_of(items[i-1])):
        p = p.replace('</w:t></w:r></w:p>', '</w:t></w:r>' + f'<w:r><w:rPr><w:b w:val="0"/>{LANG}</w:rPr>' +
                      t(f' 방법 A에서는 이 단계와 폴더 이동 단계 대신 AISec Lab 터미널에서 aisec week {week}를 입력한다.') + '</w:r></w:p>', 1)
        log.append(f'Week{week} 1단계')

    out.append(p)

    # 5) 1절 머리에 방법 A 넣기
    if st == '1' and tx.startswith('1. 가장 먼저 해야 할 일'):
        out += [
            para('방법 A. AISec Lab 설치 프로그램(권장)', '21'),
            para('AISec Lab은 이 실습 패키지와 Python 3.11, 필요한 패키지를 모두 담은 실습 전용 WSL 배포판이다. PC에 설치된 Python이나 다른 프로그램을 바꾸지 않고, 가상환경도 만들 필요가 없다. 설치 화면과 자세한 사용법은 함께 배포하는 『AISec Lab 실습 안내서』에 있다.'),
            para('1단계. 설치 파일을 실행한다', 'StepHeading'),
            para('교재 자료실에서 AISecLab-Setup-2027.1.exe를 받아 실행하고 [다음] → 실습 수칙 [동의] → [설치] → [마침] 순서로 누른다. Windows 10 22H2 이상(x64)과 CPU 가상화가 필요하다. WSL이 없는 PC는 관리자 권한과 재부팅이 한 번 필요하다.'),
            para('2단계. AISec Lab 터미널을 연다', 'StepHeading'),
            para('시작 메뉴 > AISec Lab > AISec Lab 터미널을 연다. 터미널은 실습 폴더에서 시작한다. 실습 폴더는 Windows에서 %USERPROFILE%\\AISecLab(예: C:\\Users\\student\\AISecLab)이며, 탐색기와 Excel로 바로 열 수 있고 실습실을 제거해도 남는다.'),
            para('3단계. 환경 점검을 실행한다', 'StepHeading'),
            code('aisec check'),
            para('모든 필수 항목이 PASS이면 실습을 시작한다. 방법 A에는 torch가 이미 들어 있어 Week03용 환경을 따로 만들지 않는다.'),
            para('4단계. 주차 폴더로 이동해 실습한다', 'StepHeading'),
            code('aisec week 05'), code('python student_lab.py'), code('aisec submit 05'),
            para('aisec week NN은 Week NN 폴더로 이동하고 할 일을 보여 준다. 그다음은 이 가이드의 Week별 ‘단계별 수행 방법’을 따른다. 방법 A에서는 ‘환경 활성화’ 단계를 건너뛰고, 명령과 경로의 \\는 /로 바꿔 쓴다(예: python verify_log.py submission/W10_decision_log.jsonl). 제출 점검은 aisec submit NN으로 하며, 통과하면 실습 폴더의 ‘제출물’ 폴더에 제출용 zip이 만들어진다.'),
            para('방법 B. Python 직접 설치', '21'),
            para('설치 프로그램을 쓸 수 없는 PC(Windows on ARM, WSL이 막힌 학교·회사 PC 등)는 아래 1~5단계로 직접 준비한다. macOS·Linux는 Docker로 AISec Lab 이미지를 쓸 수 있다(『AISec Lab 실습 안내서』 부록 A).'),
        ]
        log.append('1절 방법 A')

    # 6) 2절 오류표 뒤 안내
    if p.startswith('<w:tbl') and i > 0 and text_of(items[i-1]).startswith('2. 초보자가'):
        out.append(para('위 표는 주로 방법 B(직접 설치)의 오류다. 방법 A(AISec Lab)에서 생기는 문제와 조치는 『AISec Lab 실습 안내서』 6절 ‘막히는 곳’에 있다. 먼저 aisec doctor를 실행해 진단 보고서를 확인한다.'))
        log.append('2절 안내')

    # 7) 3절 제출 규칙에 점검 명령 추가
    if tx.startswith('실제 외부 서비스, 타인의 계정, 학교 운영 시스템에는') and st == 'a0':
        out.append(set_text(p, '제출 전에 제출물 점검을 실행한다. 방법 A는 aisec submit NN(통과하면 ‘제출물’ 폴더에 제출용 zip 생성), 방법 B는 python common\\submission_check.py WeekNN_폴더이름. PASS는 필수 파일과 기본 형식만 확인하며 정답·보안성을 보증하지 않는다.'))
        log.append('3절 제출 점검')

x = head + body[:blocks[0].start()] + ''.join(out) + body[blocks[-1].end():]
open(P, 'w', encoding='utf-8').write(x)
print('\n'.join(log))

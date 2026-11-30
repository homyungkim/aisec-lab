"""실습가이드 v1.7에 Week별 캡처를 넣고 그림 번호를 다시 매긴다.
사용: python3 add_figs.py <풀어 둔 docx 폴더> <캡처 폴더>
캡처 파일이 없으면 그 그림은 건너뛴다(로그에 남김).
"""
import os, re, sys, html, struct, shutil

U, SHOTS = sys.argv[1], sys.argv[2]
DOC = os.path.join(U, 'word', 'document.xml')
RELS = os.path.join(U, 'word', '_rels', 'document.xml.rels')
x = open(DOC, encoding='utf-8').read()
rels = open(RELS, encoding='utf-8').read()
CT = os.path.join(U, '[Content_Types].xml')
ct = open(CT, encoding='utf-8').read()
if 'Extension="png"' not in ct:
    ct = ct.replace('<Default ', '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    open(CT, 'w', encoding='utf-8').write(ct)

MAXW = 6675120        # 기존 그림 1과 같은 폭(EMU)
MAXH = 4200000        # 세로 상한(약 11.7cm)
log = []
rid_n = [900]
pic_n = [100]

def png_size(path):
    with open(path, 'rb') as f:
        d = f.read(24)
    return struct.unpack('>II', d[16:24])

def figure(name, caption):
    path = os.path.join(SHOTS, name + '.png')
    if not os.path.exists(path):
        log.append(f'없음: {name}')
        return ''
    w, h = png_size(path)
    cx = MAXW; cy = int(cx * h / w)
    if cy > MAXH:
        cy = MAXH; cx = int(cy * w / h)
    rid_n[0] += 1; pic_n[0] += 1
    rid = f'rIdW{rid_n[0]}'; pid = pic_n[0]
    fn = f'aiseclab_{name}.png'
    shutil.copy(path, os.path.join(U, 'word', 'media', fn))
    global rels
    rels = rels.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{fn}"/></Relationships>')
    d = html.escape(caption)
    pic = (f'<w:p><w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
           f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
           f'<wp:docPr id="{pid}" name="Picture {pid}" descr="{d}" title="{d}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="0" name="{fn}" descr="{d}"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
           f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    cap = ('<w:p><w:pPr><w:jc w:val="center"/><w:rPr><w:lang w:eastAsia="ko-KR"/></w:rPr></w:pPr><w:r><w:rPr><w:i/><w:sz w:val="16"/><w:lang w:eastAsia="ko-KR"/></w:rPr>'
           f'<w:t xml:space="preserve">그림 0. {html.escape(caption)}</w:t></w:r></w:p>')
    log.append(f'넣음: {name}')
    return pic + cap

# Week별 그림: (Week, [(파일, 설명)]) — 각 Week의 '단계별 수행 방법' 바로 앞에 넣는다
WEEK = {
    '01': [('w01-folder', 'Week01 실습 폴더(방법 A: aisec open 01)'), ('w01-excel', 'Excel로 작성하는 신뢰 경계표(submission 폴더의 제출용 복사본)')],
    '02': [('w02-excel', 'Excel로 연 교육용 ATLAS 카드(data/atlas_cards.csv)')],
    '03': [('w03-run', 'Week03 기준 실행(방법 A: aisec week 03 → python student_lab.py)'), ('w03-plot', 'Week03 결과 그림 W03_accuracy.png')],
    '04': [('w04-text', '나쁜 요구사항 예시(data/example_requirements.txt)')],
    '05': [('w05-run', 'Week05 기준 실행: 네 방어 모드의 ASR 비교'), ('w05-plot', 'Week05 결과 그림 W05_comparison.png')],
    '06': [('w06-run', 'Week06 기준 실행: 통제 단계별 문서 판정')],
    '07': [('w07-policy', '제출용으로 복사한 정책 JSON(메모장)'), ('w07-check', '정책 판정기 실행(python policy_check.py submission/…_W07_policy.json)')],
    '08': [('w08-run', 'Week08 기준 실행: 프로파일별 탐지 결과'), ('w08-plot', 'Week08 결과 그림 W08_timeline.png')],
    '09': [('w09-run', 'Week09 기준 실행: 센서 비교와 상태 전이'), ('w09-plot', 'Week09 결과 그림 W09_state_transition.png')],
    '10': [('w10-run', 'Week10 기준 실행: 프로파일별 행동 결정'), ('w10-verify', '행동 기록 해시 체인 검증(python verify_log.py submission/W10_decision_log.jsonl)')],
    '11': [('w11-excel', 'Excel로 연 위험등록부 템플릿')],
    '12': [('w12-excel', 'Excel로 연 추적 사슬 템플릿')],
    '13': [('w13-folder', 'Week13 report 폴더의 템플릿'), ('w13-hash', '증적 해시 기록(python hash_evidence.py evidence)')],
}
INTRO = [('w00-week-folder', '방법 A의 실습 폴더: Windows 탐색기에서 본 Week05 폴더'), ('w99-submit', '방법 A의 제출물 점검(aisec submit 05)')]

head, body = x[:x.index('<w:body>')], x[x.index('<w:body>'):]
blocks = list(re.finditer(r'<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>', body, re.S))
def text_of(p): return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
def style_of(p):
    m = re.search(r'<w:pStyle w:val="([^"]+)"', p); return m.group(1) if m else ''
out, week = [], None
items = [m.group(0) for m in blocks]
for i, p in enumerate(items):
    st, tx = style_of(p), text_of(p)
    if st == 'WeekTitle':
        m = re.search(r'Week(\d\d)', tx); week = m.group(1) if m else None
    if st == '21' and tx == '단계별 수행 방법' and week in WEEK:
        out.append(''.join(figure(n, c) for n, c in WEEK.pop(week)))
    if st == '21' and tx == '방법 B. Python 직접 설치':
        out.append(''.join(figure(n, c) for n, c in INTRO))
    out.append(p)
x = head + body[:blocks[0].start()] + ''.join(out) + body[blocks[-1].end():]

# 그림 번호 다시 매기기
n = [0]
def renum(m):
    n[0] += 1; return f'{m.group(1)}그림 {n[0]}.'
x = re.sub(r'(<w:t[^>]*>)그림 \d+\.', renum, x)
open(DOC, 'w', encoding='utf-8').write(x)
open(RELS, 'w', encoding='utf-8').write(rels)
print('\n'.join(log)); print('그림 수', n[0])

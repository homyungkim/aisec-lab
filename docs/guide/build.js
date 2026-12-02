// AISec Lab 실습 안내서(Word) 생성: node build.js <판> <출력.docx>
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell,
  HeadingLevel, AlignmentType, WidthType, ShadingType, BorderStyle, LevelFormat,
  Footer, Header, PageNumber, TableOfContents, PageBreak,
} = require('docx');

const VER = process.argv[2] || '2027.1.2';
const OUT = process.argv[3] || `AISecLab-Guide-${VER}.docx`;
const IMG = path.join(__dirname, '..', 'shots'); // docs/shots 의 캡처를 쓴다
const FONT = '맑은 고딕';
const MONO = 'Consolas';
const CONTENT_W = 9638; // A4, 여백 2cm (11906-2*1134)

// ---------- 작은 도우미 ----------
let figNo = 0, tabNo = 0;
const runs = (s, opt = {}) => {
  // `코드`와 **굵게** 를 TextRun으로 나눈다
  const out = [];
  const re = /(`[^`]+`|\*\*[^*]+\*\*)/g;
  let last = 0, m;
  while ((m = re.exec(s))) {
    if (m.index > last) out.push(new TextRun({ text: s.slice(last, m.index), ...opt }));
    const t = m[0];
    if (t.startsWith('`')) out.push(new TextRun({ text: t.slice(1, -1), font: MONO, size: 19, ...opt, shading: { type: ShadingType.CLEAR, fill: 'F1F3F5', color: 'auto' } }));
    else out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...opt }));
    last = m.index + t.length;
  }
  if (last < s.length) out.push(new TextRun({ text: s.slice(last), ...opt }));
  return out;
};
const P = (s, o = {}) => new Paragraph({ children: runs(s), spacing: { after: 120, line: 300 }, ...o });
const H1 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(s)] });
const H2 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(s)] });
const B = (s, level = 0) => new Paragraph({ children: runs(s), numbering: { reference: 'bul', level }, spacing: { after: 60, line: 290 } });
const N = (s, ref = 'num') => new Paragraph({ children: runs(s), numbering: { reference: ref, level: 0 }, spacing: { after: 60, line: 290 } });
const CODE = (lines) => lines.map((l, i) => new Paragraph({
  children: [new TextRun({ text: l, font: MONO, size: 19 })],
  shading: { type: ShadingType.CLEAR, fill: 'F1F3F5', color: 'auto' },
  spacing: { before: i === 0 ? 60 : 0, after: i === lines.length - 1 ? 140 : 0, line: 260 },
  indent: { left: 200, right: 200 },
}));
const NOTE = (s) => new Paragraph({
  children: runs(s),
  shading: { type: ShadingType.CLEAR, fill: 'EEF4FB', color: 'auto' },
  border: { left: { style: BorderStyle.SINGLE, size: 18, color: '2F6DB5', space: 8 } },
  indent: { left: 240 }, spacing: { before: 80, after: 160, line: 290 },
});

function FIG(file, title, desc, maxH = 4.3) {
  figNo += 1;
  const buf = fs.readFileSync(path.join(IMG, file));
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  let wIn = 6.3, hIn = wIn * h / w;
  if (hIn > maxH) { hIn = maxH; wIn = hIn * w / h; }
  const out = [
    new Paragraph({
      alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: 'png', data: buf, transformation: { width: Math.round(wIn * 96), height: Math.round(hIn * 96) },
        altText: { title: `그림 ${figNo}`, description: title, name: file } })],
    }),
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: !!desc, spacing: { after: desc ? 40 : 200 },
      children: [new TextRun({ text: `그림 ${figNo} `, bold: true, size: 19 }), new TextRun({ text: title, size: 19 })] }),
  ];
  if (desc) out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 220 }, children: runs(desc, { size: 18, color: '555555' }) }));
  return out;
}

const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFC5CC' };
const borders = { top: border, bottom: border, left: border, right: border };
function TABLE(title, header, rows, widths) {
  tabNo += 1;
  const total = widths.reduce((a, b) => a + b, 0);
  const scale = CONTENT_W / total; const ws = widths.map((x) => Math.round(x * scale));
  ws[ws.length - 1] += CONTENT_W - ws.reduce((a, b) => a + b, 0);
  const cell = (t, i, head) => new TableCell({
    borders, width: { size: ws[i], type: WidthType.DXA },
    shading: head ? { type: ShadingType.CLEAR, fill: 'E3EAF2', color: 'auto' } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(t).split('\n').map((line) => new Paragraph({ spacing: { after: 0, line: 270 }, children: runs(line, { size: 19, bold: head || undefined }) })),
  });
  return [
    new Paragraph({ keepNext: true, spacing: { before: 160, after: 80 }, children: [new TextRun({ text: `표 ${tabNo} `, bold: true, size: 19 }), new TextRun({ text: title, bold: true, size: 19 })] }),
    new Table({
      width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: ws,
      rows: [new TableRow({ tableHeader: true, children: header.map((h, i) => cell(h, i, true)) }),
        ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false)) }))],
    }),
    new Paragraph({ spacing: { after: 120 }, children: [] }),
  ];
}

// ---------- 본문 ----------
const body = [];
const add = (...xs) => xs.flat().forEach((x) => body.push(x));

// 표지
add(
  new Paragraph({ spacing: { before: 2400, after: 200 }, children: [new TextRun({ text: 'AISec Lab 실습 안내서', bold: true, size: 56, color: '1F3B63' })] }),
  new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: '『AI 보안의 이해와 실제 — 생성형 AI·에이전트·자율시스템의 위협과 대응』', size: 26 })] }),
  new Paragraph({ spacing: { after: 1600 }, children: [new TextRun({ text: `실습실 설치와 사용 · ${VER} 판`, size: 26, color: '555555' })] }),
  P('이 안내서는 교재의 제1장~제13장 공식 실습(Week01~Week13)을 설치 프로그램 하나로 준비하고 쓰는 방법을 설명한다. 수업에서 실습을 진행하는 교수자와 혼자 책으로 공부하는 독자를 함께 대상으로 한다. 1~7절은 모두가 읽고, 8절은 교수자가 더 읽는다.'),
  P('지은이 김호명·김종범 · 도서출판 홍릉'),
  new Paragraph({ children: [new PageBreak()] }),
  new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: '차례', bold: true, size: 32, color: '1F3B63' })] }),
  new TableOfContents('차례', { hyperlink: true, headingStyleRange: '1-2' }),
  new Paragraph({ children: [new PageBreak()] }),
);

// 1
add(H1('1. 이 안내서와 실습실'),
  H2('무엇이 설치되나'),
  P('설치 프로그램은 Windows에 실습 전용 WSL2 배포판 `aisec-lab`을 하나 만든다. 실습 코드는 모두 이 배포판 안의 Python 3.11에서 실행한다. 학생이 작성하는 파일과 실행 결과는 Windows 쪽 실습 폴더 `%USERPROFILE%\\AISecLab`(예: `C:\\Users\\student\\AISecLab`)에 저장되므로 Excel과 탐색기로 바로 열 수 있다.'),
  TABLE('aisec-lab 배포판의 구성', ['구성 요소', '버전', '쓰는 곳'], [
    ['Python', '3.11', '모든 실행형 실습'],
    ['numpy·pandas·matplotlib·scikit-learn', '2.4.6·2.3.3·3.11.2·1.9.1', '실행형 실습 전체'],
    ['torch(CPU 전용)', '2.15.0', 'Week03 FGSM·멤버십 추론'],
    ['Ollama(모델 없음)', '0.40.19', 'Week05 선택 과제(실제 LLM 트랙)'],
    ['aisec 명령', VER, '실습 폴더 이동·실행·제출 점검'],
    ['학생용 실습 패키지', 'r17 최종본', 'Week01~Week13 폴더와 common 폴더'],
  ], [34, 26, 40]),
  P('설치 프로그램은 다음을 바꾸지 않는다. PC에 이미 설치된 Python, 다른 WSL 배포판, Docker Desktop, Windows 방화벽과 네트워크 설정, 사용자 폴더의 `.wslconfig` 파일이다. WSL이 처음부터 없는 PC에서만 WSL 기능을 켠다.'),
  H2('책 본문과의 관계'),
  P('실습 폴더의 내용은 교재와 함께 배포하는 학생용 실습 패키지와 같다. 각 Week 폴더의 README_FIRST.txt에 적힌 순서를 그대로 따르면 된다. 다만 README와 실습가이드는 Windows 명령 프롬프트 기준이라, 이 실습실의 터미널(리눅스)에서는 다음 두 가지가 다르다.'),
  B('가상환경을 만들고 켜는 단계(`py -3.11 -m venv .venv`, `.venv\\Scripts\\activate.bat`, `pip install`)는 건너뛴다. 필요한 패키지가 모두 설치되어 있다.'),
  B('경로 구분자는 `\\` 대신 `/`를 쓴다. 예를 들어 `python common\\submission_check.py Week05_Prompt_Injection`은 `python common/submission_check.py Week05_Prompt_Injection`이 된다. 같은 일을 하는 `aisec submit 05`를 쓰면 더 간단하다.'),
  H2('실습 수칙'),
  P('모든 실습은 교육용 모의 데이터와 실습실 안의 샌드박스만 사용한다. 실습에서 배운 프롬프트 인젝션·문서 중독·적대적 입력 등의 기법을 실제 서비스, 학교 운영 시스템, 타인의 계정, 외부 생성형 AI 서비스에 쓰지 않는다. 실제 차량·로봇·드론·설비에는 공격성 입력이나 코드를 쓰지 않는다. 설치 화면에서 이 수칙에 동의해야 설치가 진행된다.'),
);

// 2
add(H1('2. 준비'),
  TABLE('설치에 필요한 사양', ['항목', '최소', '권장'], [
    ['운영체제', 'Windows 10 22H2(빌드 19045)', 'Windows 11'],
    ['CPU', 'x64, 가상화(Intel VT-x 또는 AMD-V) 켜짐', '4코어 이상'],
    ['메모리', '4GB', '8GB 이상(Week05 LLM 트랙)'],
    ['빈 디스크', '5GB(C 드라이브)', '10GB(LLM 트랙 포함)'],
    ['인터넷', '설치 파일 받기(약 250MB)', 'LLM 트랙은 모델 약 1GB를 더 받음'],
    ['권한', 'WSL이 없는 PC만 관리자 권한과 재부팅 한 번', ''],
    ['그 밖의 프로그램', 'Excel 또는 CSV를 여는 프로그램', ''],
  ], [20, 45, 35]),
  P('Windows on ARM PC는 ' + VER + ' 판 설치 프로그램의 대상이 아니다. macOS·Linux는 부록 A의 방법(Docker)으로, 설치 프로그램을 쓸 수 없는 PC는 실습가이드의 ‘방법 B(Python 직접 설치)’로 실습한다.'),
  P('CPU 가상화가 꺼져 있으면 설치가 멈춘다. 작업 관리자의 [성능] 탭에서 CPU를 누르면 ‘가상화: 사용’인지 확인할 수 있다. ‘사용 안 함’이면 BIOS/UEFI 설정에서 켠다.'),
);

// 3
add(H1('3. 설치'),
  H2('3.1 설치 파일 받기'),
  P('설치 파일은 교재 자료실 또는 실습실 저장소의 Releases 페이지(`github.com/homyungkim/aisec-lab/releases`)에서 받는다. 받을 파일은 `AISecLab-Setup-' + VER + '.exe` 하나다.'),
  FIG('g01-releases.png', 'Releases 페이지의 설치 파일', '설치 파일(.exe), SHA-256 값(.sha256), 빌드 점검 보고서(build-report.txt)가 함께 올라와 있다.'),
  P('Edge로 받으면 다운로드 창에 ‘AISecLab-Setup-' + VER + '.exe은(는) 일반적으로 다운로드되지 않습니다’라는 경고가 뜨고 파일이 보류된다. 코드 서명이 없는 새 프로그램이라 생기는 경고다. 다음 순서로 받는다.'),
  N('다운로드 창(Ctrl+J)에서 해당 항목의 [⋯]을 누르고 [유지]를 고른다.', 'num1'),
  N('‘이 앱이 안전한지 확인할 수 없습니다’ 창이 뜨면 아래쪽 [자세히 표시]를 눌러 [그래도 유지]를 누른다. 이 창이 Edge 창 뒤에 숨는 경우가 있으니 보이지 않으면 Alt+Tab으로 찾는다.', 'num1'),
  P('받은 파일이 원본인지 확인하려면 PowerShell에서 다음을 실행해 Releases 페이지의 .sha256 파일 값과 비교한다. 대소문자는 달라도 된다.'),
  ...CODE(['cd $HOME\\Downloads', 'Get-FileHash .\\AISecLab-Setup-' + VER + '.exe -Algorithm SHA256']),
  FIG('g02-hash.png', '설치 파일의 SHA-256 확인', 'Get-FileHash 결과와 .sha256 파일의 값이 같으면 원본이다.', 3.2),

  H2('3.2 설치 파일 실행'),
  P('받은 파일을 더블클릭한다. Windows가 ‘Windows의 PC 보호’(SmartScreen) 창을 띄우면 [추가 정보]를 누른 뒤 [실행]을 누른다. 이 창은 PC 설정에 따라 나타나지 않을 수도 있다.'),
  FIG('g04-welcome.png', '설치 마법사 시작 화면', '설치되는 것과 필요한 사양을 확인하고 [다음]을 누른다.', 3.6),
  FIG('g05-license.png', '실습 수칙 동의', '‘동의합니다’를 골라야 [다음]이 눌린다.', 3.6),
  FIG('g06-ready.png', '설치 준비 완료', '[설치]를 누르면 설치가 시작된다.', 3.6),
  P('[설치]를 누르면 PowerShell 창이 열리고 다섯 단계가 차례로 진행된다. 창을 닫지 않고 기다린다.'),
  TABLE('설치 단계와 걸리는 시간', ['단계', '하는 일', '걸리는 시간'], [
    ['1/5 사전 점검', 'Windows 버전, CPU 가상화, 메모리, 빈 디스크 확인', '수 초'],
    ['2/5 WSL2 준비', 'WSL 확인. 2.1.5보다 낮으면 업데이트', '0~7분'],
    ['3/5 배포판 가져오기', 'aisec-lab 배포판 등록', '10~20초'],
    ['4/5 실습 폴더와 진단', '%USERPROFILE%\\AISecLab 만들기, aisec doctor', '5~10초'],
    ['5/5 바로가기', '시작 메뉴에 AISec Lab 폴더 만들기', '1초'],
  ], [24, 52, 24]),
  FIG('g07-progress.png', '설치 진행 창', '단계마다 [1/5]~[5/5]가 표시된다. 2단계의 WSL 업데이트는 진행 표시 없이 몇 분 동안 멈춘 것처럼 보일 수 있다.', 3.3),
  P('2026년 11월 30일 Windows 11 노트북에서 설치 프로그램의 설치 단계(PowerShell 창)는 21초가 걸렸다. WSL이 없거나 오래된 PC는 2단계 때문에 더 오래 걸린다. WSL이 아예 없는 PC는 2단계에서 관리자 권한을 묻고, 끝나면 재부팅을 요청한다. 재부팅한 뒤 설치 파일을 다시 실행한다.'),
  P('설치가 정상으로 끝나면 PowerShell 창이 잠시 뒤 닫히고 완료 화면이 나온다. 설치 중에 문제가 생기면 PowerShell 창이 닫히지 않고 오류 문구를 보여 주며, 설치 마법사도 오류와 설치 기록 파일의 위치를 알려 준다. 이때는 6절의 표를 보고 조치한다.'),
  FIG('g08-finish.png', '설치 완료', '[마침]을 누른다.', 3.6),

  H2('3.3 설치 확인'),
  P('시작 메뉴 > 모든 앱에서 AISec Lab 폴더를 찾는다. Windows 11의 ‘모든 앱’이 범주별로 묶여 보이면 오른쪽 위 [보기]를 눌러 [목록]으로 바꾼다.'),
  FIG('g09-startmenu.png', '시작 메뉴의 AISec Lab 폴더', 'AISec Lab 터미널, 실습 폴더, AISec Lab 제거 바로가기가 생긴다(정식판에는 실습 안내서 바로가기도 함께 생긴다).', 3.8),
  P('[AISec Lab 터미널]을 열면 실습 폴더에서 시작하는 터미널이 열리고 자주 쓰는 명령이 안내된다.'),
  FIG('g10-terminal.png', 'AISec Lab 터미널 첫 화면', '프롬프트 student@aisec-lab:~/aisec-lab$ 는 Windows의 실습 폴더와 같은 곳을 가리킨다.', 3.6),
  P('`aisec doctor`를 실행해 실습 환경을 점검한다. 마지막 줄이 ‘문제 0’이면 실습을 시작해도 된다. 점검 보고서는 실습 폴더에 `aisec-doctor-날짜.txt`로 저장된다.'),
  FIG('g11-doctor.png', '환경 진단(aisec doctor)', 'Python과 패키지 버전, torch 계산, 실습 폴더(Week 13개)와 쓰기 권한, 메모리, 빈 디스크, Ollama 상태를 확인한다.', 3.6),
);

// 4
add(H1('4. 기본 사용'),
  H2('4.1 터미널과 실습 폴더'),
  P('실습은 [AISec Lab 터미널]에서 한다. 실습 폴더는 터미널에서 `~/aisec-lab`, Windows에서 `%USERPROFILE%\\AISecLab`이다. 두 경로는 같은 폴더다. 시작 메뉴의 [실습 폴더] 바로가기나 터미널의 `aisec open`으로 탐색기에서 열 수 있다.'),
  P('실습 폴더에는 학생용 패키지의 Week01~Week13 폴더와 common 폴더, 제출용 zip을 모으는 ‘제출물’ 폴더가 있다. 실습실을 제거해도 이 폴더는 지워지지 않고, 다시 설치하면 그대로 이어서 쓴다.'),
  H2('4.2 aisec 명령'),
  TABLE('aisec 명령', ['명령', '하는 일'], [
    ['aisec check', '교재의 환경 점검(common/00_environment_check.py --ml) 실행'],
    ['aisec week NN', 'Week NN 폴더로 이동하고 실습 제목과 실행 파일을 보여 줌'],
    ['aisec run NN', 'Week NN의 실행형 스크립트 실행(실습 폴더에서 python student_lab.py와 같음)'],
    ['aisec submit NN', '제출물 점검(submission_check.py) 후 통과하면 제출용 zip을 ‘제출물’ 폴더에 만듦'],
    ['aisec open [NN]', '실습 폴더(또는 Week NN 폴더)를 Windows 탐색기로 열기'],
    ['aisec reset NN', 'Week NN 폴더를 처음 상태로. 지금 폴더는 _백업 폴더로 옮김'],
    ['aisec doctor', '환경 진단. 보고서를 실습 폴더에 저장'],
    ['aisec llm setup|status|stop', 'Week05 선택 과제용 Ollama 시작·모델 받기·상태·끄기'],
    ['aisec selftest [폴더]', '교수자용: 실행형 Week를 돌려 교수자용 expected와 비교'],
    ['aisec version / help', '판 번호와 전체 명령 보기'],
  ], [30, 70]),
  P('NN에는 Week 번호를 쓴다. `aisec week 5`, `aisec week 05`, `aisec week Week05`는 모두 같다. 명령 이름 뒤에서 Tab 키를 누르면 자동 완성된다.'),
  H2('4.3 결과 파일과 Excel'),
  P('실행형 실습의 결과(CSV, PNG)는 각 Week 폴더의 submission 폴더에 저장된다. `aisec open 03`처럼 Week 폴더를 탐색기로 열어 확인한다.'),
  FIG('g13-submission.png', 'Week03 결과 폴더', '실행 결과 CSV와 그래프 PNG가 submission 폴더에 생긴다.', 3.4),
  P('작성형 실습의 템플릿(report, config 폴더)과 데이터(data 폴더)는 Excel로 바로 연다. CSV 파일은 UTF-8(BOM)로 저장되어 있어 한글이 깨지지 않는다. 다만 Excel에서 저장할 때 인코딩·날짜·TRUE/FALSE 값이 바뀔 수 있으므로, 저장 형식은 ‘CSV UTF-8(쉼표로 분리)’를 고르고 원본은 먼저 복사해 둔다.'),
  FIG('g15-excel.png', 'Excel로 연 Week01 데이터 파일', '한글이 그대로 보인다.', 3.4),
);

// 5
add(H1('5. Week별 실습 진행'),
  H2('5.1 실행형 실습의 흐름'),
  P('실행형 실습은 세 단계로 진행한다. 예로 Week03을 보인다.'),
  ...CODE(['aisec week 03          # Week03 폴더로 이동', 'less README_FIRST.txt  # 수행 순서 읽기(q로 끝냄)', 'python student_lab.py  # 실행(약 10초)']),
  FIG('g12-week03.png', 'Week03 FGSM 실행', 'epsilon별 정확도와 공격 성공률, 적대적 학습 결과가 표로 출력되고 submission 폴더에 저장된다.', 3.4),
  NOTE('**수치가 교재와 조금 다를 때.** Week03의 적대적 학습 결과는 CPU에 따라 소수 둘째 자리가 달라질 수 있다. 교재 값은 0.76·0.28인데, 시험한 노트북에서는 0.77·0.27이 나왔다. 해석에는 영향이 없다. 다른 실행형 실습은 같은 값이 나온다.'),
  P('README의 지시에 따라 설정값(예: QUANT_STEP, 프로파일)을 바꾸고 다시 실행해 결과를 비교한다. 바꾼 파일을 처음 상태로 돌리려면 `aisec reset 03`을 쓴다.'),
  H2('5.2 정책 판정과 작성형 실습'),
  P('Week07은 정책 JSON을 작성하고 판정기로 결과를 미리 본다. 원본 템플릿으로 먼저 판정을 보고, submission 폴더에 복사해 고친 정책으로 다시 판정한다.'),
  ...CODE(['aisec week 07', 'python policy_check.py                                  # 원본 템플릿', 'python policy_check.py submission/20261234_홍길동_W07_policy.json']),
  FIG('g14-week07.png', 'Week07 정책 판정(원본 템플릿)', '요청마다 ALLOW·REQUIRE_APPROVAL·DENY와 근거가 출력된다. 원본 템플릿에서는 위험 요청 R09·R10이 ALLOW로 나온다.', 4.0),
  P('Week01·02·04·11·12는 실행할 스크립트가 없는 작성형 실습이다. report 폴더의 템플릿을 submission 폴더에 복사하고, 파일명에서 `_template`을 빼고 `학번_이름_`을 붙인 뒤 Excel로 채운다. 예: asset_register_template.csv → 20261234_홍길동_asset_register.csv. Week13 종합 프로젝트는 report/fill_order_guide.csv의 순서를 따르고, 증적 해시는 `python hash_evidence.py evidence`로 기록한다.'),
  H2('5.3 제출'),
  P('실습을 마치면 `aisec submit NN`으로 제출물을 점검한다. 필수 파일과 기본 형식을 모두 통과하면 제출용 zip이 실습 폴더의 ‘제출물’ 폴더에 만들어진다. 통과하지 못하면 zip을 만들지 않고 FAIL 항목을 보여 준다.'),
  FIG('g16-submit.png', '제출물 점검과 제출용 zip(aisec submit 03)', 'PASS는 필수 파일의 존재와 기본 형식만 확인한다. 분석 내용의 정답·보안성·안전성을 보증하지 않는다.', 3.4),
  FIG('g17-zip.png', '제출물 폴더', 'zip 파일 이름에는 Week 폴더 이름과 만든 시각이 붙는다. 이 파일을 과제 제출 시스템에 올린다.', 3.0),
  H2('5.4 Week별 메모'),
  TABLE('Week별 실습과 유의 사항', ['Week', '공식 실습', '형태', '유의 사항'], [
    ['01', 'AI 시스템 자산 식별과 신뢰 경계', '작성형', '여기서 정한 시스템과 식별자를 Week13까지 이어 쓴다'],
    ['02', '교육용 ATLAS 기반 위협 시나리오', '작성형', 'Week01 식별자를 이어 쓴다'],
    ['03', 'FGSM 적대적 입력과 방어', '실행형', '선택: python membership_inference.py. 소수 둘째 자리 차이는 5.1 참고'],
    ['04', 'LLM 신뢰 경계와 시험 가능한 요구사항', '작성형', 'data/example_requirements.txt를 참고한다'],
    ['05', '프롬프트 인젝션과 다층 가드레일', '실행형', '선택: 실제 LLM 트랙(5.5)'],
    ['06', 'RAG 문서 중독과 출처·무결성·격리', '실행형', ''],
    ['07', '에이전트 도구 권한 정책 설계', '실행형+작성형', '정책 JSON은 submission 폴더에 복사해 고친다(5.2)'],
    ['08', '운영 로그 이상 탐지와 사고 타임라인', '실행형', '프로파일 sensitive·balanced·lenient를 비교한다'],
    ['09', '교차 모달 신뢰도와 안전 상태 전이', '실행형', ''],
    ['10', '로봇 로컬 안전제어기와 행동 기록', '실행형', 'python verify_log.py submission/W10_decision_log.jsonl. 선택: python drone_geofence.py'],
    ['11', 'AI 위험평가와 잔여 위험', '작성형', '근거는 제5~10장 실습 결과에서 고른다'],
    ['12', '거버넌스와 통합 설계', '작성형', ''],
    ['13', '보안 AX와 AI 보안체계 종합 설계 프로젝트', '팀 프로젝트', '11주차 착수·12주차 중간 점검·13주차 발표. fill_order_guide.csv 순서대로'],
  ], [8, 38, 15, 39]),
  H2('5.5 선택 과제: Week05 실제 LLM 트랙'),
  P('Week05의 선택 과제는 실습실 안에서 소형 공개 모델을 돌려 프롬프트 인젝션을 시험한다. 처음 한 번 모델(약 1GB)을 받아야 하므로 인터넷이 필요하고, 메모리 8GB 이상을 권장한다.'),
  ...CODE(['aisec llm setup                 # Ollama 시작과 qwen2.5:1.5b 받기', 'aisec week 05', 'python llm_track.py --model qwen2.5:1.5b --repeat 3 --temperature 0.7', 'aisec llm stop                  # 끝나면 끄기']),
  P('메모리가 적으면 `aisec llm setup qwen2.5:0.5b`처럼 더 작은 모델을 받는다. LLM 응답은 실행할 때마다 달라질 수 있으므로 반복 횟수(--repeat)를 늘려 비율로 비교한다.'),
);

// 6
add(H1('6. 막히는 곳'),
  P('먼저 `aisec doctor`를 실행한다. 보고서가 실습 폴더에 `aisec-doctor-날짜.txt`로 저장된다. 교수자에게 질문할 때 이 파일을 함께 보낸다. 설치 기록은 `%TEMP%` 폴더의 `aisec-lab-install-날짜.log`에 남는다.'),
  TABLE('자주 만나는 문제와 조치', ['증상', '원인', '조치'], [
    ['Edge가 설치 파일을 ‘확인되지 않음’으로 보류', '코드 서명이 없는 새 프로그램', '3.1의 순서로 [유지] → [그래도 유지]'],
    ['설치 1단계에서 ‘CPU 가상화가 꺼져 있습니다’', 'BIOS/UEFI의 가상화 설정', 'VT-x 또는 AMD-V(SVM)를 켜고 다시 설치'],
    ['설치 1단계에서 빈 공간 부족', 'C 드라이브 5GB 미만', '공간을 비우고 다시 설치'],
    ['‘이미 aisec-lab 배포판이 있습니다’', '이전 설치가 남아 있음', '시작 메뉴 > AISec Lab > AISec Lab 제거 후 다시 설치(실습 폴더는 남음)'],
    ['2단계에서 몇 분 동안 멈춤', 'WSL 업데이트를 받는 중', '창을 닫지 않고 기다린다'],
    ['2단계 뒤 ‘재부팅한 뒤 다시 실행하세요’', 'WSL을 처음 켬', '재부팅 후 설치 파일을 다시 실행'],
    ['‘설치는 끝났지만 진단에서 문제가 나왔습니다’', 'doctor의 ‘문제’ 항목', '설치 기록과 doctor 보고서의 문제 줄을 본다'],
    ['python이 ‘No such file’ 오류', 'Week 폴더 밖에서 실행', 'aisec week NN으로 폴더에 들어간 뒤 실행'],
    ['README의 명령이 오류(경로에 \\)', 'Windows 경로 표기', '\\를 /로 바꾸거나 aisec 명령을 쓴다(1절)'],
    ['Excel에서 저장한 CSV가 제출 점검에서 FAIL', '인코딩·형식이 바뀜', '‘CSV UTF-8(쉼표로 분리)’로 다시 저장'],
    ['수치가 교재와 소수 둘째 자리에서 다름', 'CPU·라이브러리 차이', 'Week03은 정상(5.1). 다른 Week는 aisec reset NN 후 다시 실행'],
    ['aisec llm setup에서 모델 받기 실패', '인터넷 끊김, 학교·회사 프록시', '다른 네트워크에서 다시 실행. 기본 실습에는 필요 없음'],
  ], [34, 26, 40]),
  P('Docker Desktop이나 다른 WSL 배포판과 함께 써도 된다. aisec-lab 배포판은 그 어느 것도 바꾸지 않는다.'),
);

// 7
add(H1('7. 업데이트와 제거'),
  H2('7.1 업데이트'),
  P('`aisec version`으로 지금 판을 확인한다. 새 판이 나오면 Releases 페이지와 교재 자료실에 올라온다. ' + VER + ' 판은 덮어쓰기 설치를 하지 않는다. 제거한 뒤 새 설치 파일로 설치한다. 실습 폴더는 제거해도 남으므로 작업은 그대로 이어진다.'),
  H2('7.2 제거'),
  P('시작 메뉴 > AISec Lab > [AISec Lab 제거]를 실행한다. Windows 설정 > 앱 > 설치된 앱의 ‘AISec Lab ' + VER + '’을 제거해도 된다. 시작 메뉴로 제거하면 계속할지 한 번 묻는다.'),
  FIG('g19-uninstall.png', '시작 메뉴로 제거할 때의 확인 질문', '실습 폴더는 지워지지 않는다는 안내가 함께 나온다.', 2.6),
  P('제거하면 aisec-lab 배포판과 그 가상 디스크(약 1.5GB), 시작 메뉴 바로가기, 설치 폴더가 지워진다. 실습 폴더 `%USERPROFILE%\\AISecLab`, WSL 기능, 다른 배포판, Docker Desktop은 그대로 남는다. 실습 폴더까지 지우려면 제거한 뒤 탐색기에서 직접 지운다.'),
);

// 8
add(H1('8. 교수자 안내'),
  H2('8.1 수업 전 준비'),
  P('설치는 첫 실습 주 전에 과제로 내는 편이 좋다. 설치는 대개 몇 분이면 끝나지만, WSL이 없는 PC는 재부팅이 한 번 필요하고 학교·회사 PC는 관리자 권한이 막혀 있을 수 있기 때문이다. 첫 시간에는 `aisec doctor` 결과 화면을 제출하게 하면 설치 문제를 미리 찾을 수 있다.'),
  P('실습실 PC에 설치할 때는 설치 파일 하나만 있으면 된다. 실습 이미지가 설치 파일에 모두 들어 있어 인터넷이 없어도 설치된다(Week05 LLM 트랙 제외). 관리자가 WSL을 막아 둔 PC는 실습가이드의 ‘방법 B’로 실습한다.'),
  H2('8.2 실습실 점검(selftest)'),
  P('교수자용 실습 패키지(AI_Security_Lab_Instructor.zip)를 풀어 두고, 그 폴더를 주어 selftest를 실행하면 실행형 Week를 기준 실행해 교수자용 expected CSV와 비교한다. 학생 실습 폴더는 바뀌지 않는다(임시 폴더에 복사해 실행한다).'),
  ...CODE(['aisec selftest /mnt/c/Users/<이름>/Downloads/AI_Security_Lab_Instructor_Package']),
  P('결과가 ‘정상 expected CSV n개 일치’이면 그 PC의 실습실이 교재와 같은 결과를 낸다는 뜻이다. ‘허용 오차 내’는 소수 둘째 자리까지의 차이(0.02 이내)다. Week07은 expected가 없어 실행 여부만 본다. 결과 보고서는 실습 폴더에 `aisec-selftest-날짜.json`으로 저장된다. 점검이 끝나면 교수자용 폴더는 학생 PC에 남기지 않는다.'),
  H2('8.3 평가에 쓰기'),
  P('`aisec submit`의 PASS는 필수 파일과 기본 형식만 확인한다. 분석 내용의 정답·보안성·안전성은 교수자용 모범답안과 채점 기준으로 평가한다. 중간·기말평가는 Week 번호에 포함하지 않는다.'),
  H2('8.4 교수자 자료'),
  P('교수자용 실습 패키지(expected 결과, 완성 예시)와 연습문제 모범답안·채점 기준은 출판사를 통해 교수자에게만 제공한다. 실습실 저장소와 설치 파일에는 넣지 않는다.'),
);

// 부록
add(H1('부록 A. macOS·Linux에서 쓰기'),
  P('같은 실습 환경을 컨테이너 이미지로도 제공한다. Docker Desktop(macOS) 또는 Docker Engine(Linux)이 있으면 다음 명령으로 쓴다. 처음 실행하면 비어 있는 실습 폴더에 학생용 패키지를 복사한다. 이후의 사용법은 이 안내서와 같다(`aisec open`과 같이 Windows 탐색기를 쓰는 명령 제외).'),
  ...CODE(['mkdir -p ~/AISecLab', 'docker run -it --rm -v ~/AISecLab:/home/student/aisec-lab ghcr.io/homyungkim/aisec-lab:' + VER]),
  P('Apple Silicon Mac에서는 x64 이미지를 에뮬레이션으로 실행하므로 Week03이 더 오래 걸릴 수 있다.'),
  H1('부록 B. 실습실이 쓰는 경로'),
  TABLE('주요 경로', ['경로', '내용'], [
    ['%USERPROFILE%\\AISecLab', '실습 폴더(학생 작업물). 제거해도 남음'],
    ['%USERPROFILE%\\AISecLab\\제출물', 'aisec submit이 만든 제출용 zip'],
    ['%LOCALAPPDATA%\\AISecLab', '설치 폴더(배포판 가상 디스크, 제거 스크립트)'],
    ['%TEMP%\\aisec-lab-install-날짜.log', '설치 기록'],
    ['/opt/aisec (배포판 안)', 'Python 가상환경, 학생용 패키지 원본, selftest'],
  ], [42, 58]),
);

// ---------- 문서 ----------
const doc = new Document({
  creator: '김호명·김종범', title: 'AISec Lab 실습 안내서', description: `AISec Lab ${VER} 설치와 사용`,
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 32, bold: true, color: '1F3B63' }, paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: '1F3B63', space: 4 } } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: '2F6DB5' }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 260 } } } }] },
    { reference: 'num', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 300 } } } }] },
    { reference: 'num1', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 300 } } } }] },
  ] },
  features: { updateFields: true },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: `AISec Lab 실습 안내서 · ${VER}`, size: 16, color: '888888' })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '666666' })] })] }) },
    children: body,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log('저장:', OUT, b.length, 'bytes, 그림', figNo, '표', tabNo); });

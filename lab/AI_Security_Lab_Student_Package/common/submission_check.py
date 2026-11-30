from pathlib import Path
import sys, csv, json, zipfile

if len(sys.argv) != 2:
    print(r"사용법: python common\submission_check.py Week05_Prompt_Injection")
    raise SystemExit(1)
root = Path(__file__).resolve().parents[1]
week_arg = Path(sys.argv[1].strip().rstrip('\\/'))
week = week_arg if week_arg.is_absolute() else root / week_arg
req = week / "required_outputs.txt"
if not week.exists() or not req.exists():
    print("실습 폴더 또는 필수 파일 목록을 찾을 수 없습니다:", week)
    raise SystemExit(1)

sub = week / 'submission'
PREFIXES = ('학번_이름_', '팀명_')


def candidates(pattern):
    """required_outputs.txt의 한 줄을 실제 제출 파일 후보 목록으로 바꾼다."""
    for prefix in PREFIXES:
        if pattern.startswith(prefix):
            suffix = pattern[len(prefix):]
            return sorted(sub.glob('*_' + suffix))
    return [sub / pattern]


def template_files():
    """원본 템플릿(report·config 폴더)을 그대로 제출했는지 비교하기 위한 목록."""
    files = []
    for folder in ('report', 'config'):
        d = week / folder
        if d.exists():
            files += [p for p in d.iterdir() if p.is_file()]
    return files


TEMPLATES = template_files()


def validate(path):
    if not path.exists() or not path.is_file() or path.stat().st_size == 0:
        return False, '파일 없음 또는 빈 파일'
    data = path.read_bytes()
    for t in TEMPLATES:
        if t.read_bytes() == data:
            return False, f'템플릿 원본({t.name})과 내용이 같음: 직접 작성한 내용을 저장했는지 확인'
    ext = path.suffix.lower()
    try:
        if ext == '.csv':
            with path.open(encoding='utf-8-sig', newline='') as f:
                rows = list(csv.reader(f))
            if not rows or not any(c.strip() for c in rows[0]):
                return False, 'CSV 헤더 없음'
            if not any(any(c.strip() for c in r) for r in rows[1:]):
                return False, 'CSV 데이터 행 없음(헤더만 있음)'
        elif ext == '.json':
            json.loads(path.read_text(encoding='utf-8-sig'))
        elif ext == '.zip':
            with zipfile.ZipFile(path) as z:
                if not z.namelist():
                    return False, 'ZIP 내부 파일 없음'
        elif ext in {'.png', '.pdf'} and path.stat().st_size < 100:
            return False, '이미지/PDF 파일 크기가 지나치게 작음'
    except UnicodeDecodeError:
        return False, '인코딩 오류: UTF-8(CSV UTF-8)로 다시 저장'
    except Exception as e:
        return False, f'형식 오류: {e}'
    return True, '형식 확인 완료'


names = [x.strip() for x in req.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
failed = []
print('[제출 파일·형식 점검]', week.name)
for name in names:
    cs = candidates(name)
    if not cs:
        hint = ''
        if name.startswith(PREFIXES):
            stem = next(name[len(p):] for p in PREFIXES if name.startswith(p))
            wrong = sorted(sub.glob('*' + Path(stem).stem + '*'))
            if wrong:
                hint = f" (비슷한 파일 {wrong[0].name} 발견: 파일명을 '{name}' 형식으로 바꾸세요)"
        print('FAIL', name, '- 파일 없음' + hint)
        failed.append(name)
        continue
    found = False
    first_msg = None
    for p in cs:
        ok, msg = validate(p)
        if first_msg is None:
            first_msg = f'{p.name}: {msg}'
        if ok:
            found = True
            break
    print(('PASS' if found else 'FAIL'), name, '-', '파일명·기본 형식 확인' if found else first_msg)
    if not found:
        failed.append(name)
if failed:
    print(f'\n실패 {len(failed)}개:', ', '.join(failed))
    raise SystemExit(2)
print('\n제출 점검 완료: 모든 필수 파일의 존재와 기본 형식을 확인했습니다.')
print('주의: PASS는 정답 여부, 내용 정확성, 보안성 또는 안전성을 보증하지 않습니다.')

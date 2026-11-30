from pathlib import Path
import argparse
import importlib
import sys

parser = argparse.ArgumentParser(description="AI 보안 실습 환경 점검")
parser.add_argument("--ml", action="store_true", help="3주차용 torch까지 점검")
args = parser.parse_args()

failures = []
version = sys.version_info
print("[1] Python 버전:", sys.version.split()[0])
if version < (3, 10):
    failures.append("Python 3.10 이상이 필요합니다. Python 3.11.x를 권장합니다.")
elif version >= (3, 13):
    print("주의: Python 3.13 이상은 일부 패키지와 호환되지 않을 수 있습니다. 3.11.x를 권장합니다.")
else:
    print("PASS: Python 버전")

packages = ["numpy", "pandas", "matplotlib", "sklearn"]
if args.ml:
    packages.append("torch")

print("[2] 필수 패키지")
for name in packages:
    try:
        module = importlib.import_module(name)
        print("PASS:", name, getattr(module, "__version__", "버전 정보 없음"))
    except Exception as exc:
        failures.append(f"{name} 불러오기 실패: {exc}")
        print("FAIL:", name, "->", exc)
        if "4551" in str(exc) or "애플리케이션 제어" in str(exc) or "Application Control" in str(exc):
            print("  도움말: Windows의 '애플리케이션 제어 정책'(Windows 11 스마트 앱 컨트롤 등)이 torch 파일을 막은 경우입니다.")
            print("  도움말: 설치 직후 처음 실행할 때 잠시 막혔다가 풀리기도 하므로 1~2분 뒤 같은 명령을 다시 실행합니다.")
            print("  도움말: 계속 막히면 학교·회사 PC는 관리자에게 문의하고, 개인 PC는 Windows 보안 > 앱 및 브라우저 컨트롤 설정을 확인하거나 다른 PC·Google Colab에서 실행합니다.")

root = Path(__file__).resolve().parents[1]
print("[3] 실습 패키지 위치:", root)
expected_weeks = [root / f"Week{i:02d}_" for i in range(1, 14)]
missing_weeks = []
for prefix in expected_weeks:
    if not any(root.glob(prefix.name + "*")):
        missing_weeks.append(prefix.name + "*")
if missing_weeks:
    failures.append("장 실습 폴더 누락: " + ", ".join(missing_weeks))
else:
    print("PASS: 13개 장별 실습 폴더")

print("[4] 쓰기 권한")
test = root / "common" / "_write_test.txt"
try:
    test.write_text("ok", encoding="utf-8")
    test.unlink()
    print("PASS: 파일 쓰기 가능")
except Exception as exc:
    failures.append(f"폴더 쓰기 실패: {exc}")
    print("FAIL: 폴더 쓰기 권한 ->", exc)

print("\n[점검 결과]")
if failures:
    for item in failures:
        print("FAIL:", item)
    print("위 FAIL 항목을 해결한 뒤 다시 실행하세요.")
    raise SystemExit(2)
print("모든 필수 항목이 PASS입니다. 실습을 시작해도 됩니다.")

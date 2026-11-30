"""AISec Lab selftest: 실행형 Week를 기준 실행하고 교수자용 expected CSV와 비교한다.

사용법: python selftest.py <실습 폴더> [--expected <교수자용 패키지 폴더>] [--json <보고서>]
- 실습 폴더를 임시 폴더로 복사해 실행하므로 학생 작업물은 바뀌지 않는다.
- expected가 없으면 실행 성공 여부만 본다.
"""
from pathlib import Path
import argparse, csv, json, math, os, shutil, subprocess, sys, tempfile, time

RUNS = [  # (Week 접두어, 실행할 명령들)
    ("Week03", [["student_lab.py"]]),
    ("Week05", [["student_lab.py"]]),
    ("Week06", [["student_lab.py"]]),
    ("Week07", [["policy_check.py"]]),
    ("Week08", [["student_lab.py"]]),
    ("Week09", [["student_lab.py"]]),
    ("Week10", [["student_lab.py"], ["drone_geofence.py"]]),
]
TOL = 0.02  # 소수 둘째 자리까지의 OS·라이브러리 차이 허용


def cells_equal(a, b):
    if a == b:
        return "same"
    try:
        x, y = float(a), float(b)
    except ValueError:
        return "diff"
    if math.isnan(x) and math.isnan(y):
        return "same"
    return "near" if abs(x - y) <= TOL else "diff"


def compare_csv(got, exp):
    with open(got, encoding="utf-8-sig", newline="") as f:
        g = list(csv.reader(f))
    with open(exp, encoding="utf-8-sig", newline="") as f:
        e = list(csv.reader(f))
    if len(g) != len(e) or (g and e and g[0] != e[0]):
        return "diff", f"행 수·머리글 다름({len(g)}행 / 기대 {len(e)}행)"
    worst, where = "same", ""
    for i, (rg, re_) in enumerate(zip(g, e)):
        if len(rg) != len(re_):
            return "diff", f"{i+1}행 열 수 다름"
        for j, (a, b) in enumerate(zip(rg, re_)):
            r = cells_equal(a, b)
            if r == "diff":
                return "diff", f"{i+1}행 {e[0][j] if e else j}: {a} / 기대 {b}"
            if r == "near" and worst == "same":
                worst, where = "near", f"{i+1}행 {e[0][j]}: {a} / 기대 {b}"
    return worst, where


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lab")
    ap.add_argument("--expected")
    ap.add_argument("--json")
    a = ap.parse_args()
    lab = Path(a.lab).resolve()
    exp_root = Path(a.expected).resolve() if a.expected else None
    tmp = Path(tempfile.mkdtemp(prefix="aisec-selftest-"))
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONHASHSEED="0")
    report, bad = [], 0
    for prefix, cmds in RUNS:
        src = next(lab.glob(prefix + "_*"), None)
        if src is None:
            print(f"문제  {prefix}: 실습 폴더 없음"); bad += 1; continue
        work = tmp / src.name
        shutil.copytree(src, work, ignore=shutil.ignore_patterns("submission"))
        (work / "submission").mkdir()
        t0, rc, err = time.time(), 0, ""
        for c in cmds:
            p = subprocess.run([sys.executable, *c], cwd=work, env=env, capture_output=True, text=True)
            if p.returncode != 0:
                rc, err = p.returncode, (p.stderr.strip().splitlines() or [""])[-1]
                break
        sec = round(time.time() - t0, 1)
        item = {"week": src.name, "rc": rc, "seconds": sec, "files": []}
        if rc != 0:
            print(f"문제  {src.name}: 실행 실패(코드 {rc}) {err}"); bad += 1
            report.append(item); continue
        status = "실행 정상"
        ed = exp_root / src.name / "expected" if exp_root else None
        if ed and ed.is_dir():
            n = {"same": 0, "near": 0, "diff": 0, "missing": 0}
            for ef in sorted(ed.glob("*.csv")):
                gf = work / "submission" / ef.name
                if not gf.exists():
                    n["missing"] += 1; item["files"].append({"file": ef.name, "result": "missing"}); continue
                r, why = compare_csv(gf, ef)
                n[r] += 1; item["files"].append({"file": ef.name, "result": r, "detail": why})
                if r != "same":
                    print(f"        {ef.name}: {'허용 오차 내' if r == 'near' else '다름'} {why}")
            if n["diff"] or n["missing"]:
                status = f"문제 expected와 다름 {n['diff']}개·없음 {n['missing']}개"; bad += 1
            else:
                status = f"정상 expected CSV {n['same'] + n['near']}개 일치" + (f"(허용 오차 내 {n['near']}개)" if n["near"] else "")
        print(f"{status:<44} {src.name} ({sec}s)")
        report.append(item)
    shutil.rmtree(tmp, ignore_errors=True)
    if a.json:
        Path(a.json).write_text(json.dumps({"python": sys.version.split()[0], "results": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n결과:", "모두 정상" if bad == 0 else f"문제 {bad}건")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())

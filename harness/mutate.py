#!/usr/bin/env python
"""일부러 깨 보기 — 앱 코드에 버그를 한 번에 하나씩 넣고, 매핑된 테스트가 FAIL하는지 본다.

  mutate.py --list                목록
  mutate.py                       전부
  mutate.py M-001 M-006           골라서
  mutate.py --python .venv312/bin/python
넣은 버그는 매번 원래 내용으로 되돌리고 `git diff`가 비었는지 확인한다.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd, env=None):
    return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--python", default=sys.executable)
    args = ap.parse_args()
    muts = json.load(open(os.path.join(ROOT, "harness", "mutations.json"), encoding="utf-8"))
    mapping = json.load(open(os.path.join(ROOT, "harness", "mapping.json"), encoding="utf-8"))
    if args.list:
        for m in muts:
            print(m["id"], m["feature"], m["file"], "—", m["why"])
        return 0
    chosen = [m for m in muts if not args.ids or m["id"] in args.ids]
    rows, bad = [], 0
    for m in chosen:
        path = os.path.join(ROOT, m["file"])
        original = open(path, encoding="utf-8").read()
        if original.count(m["old"]) != 1:
            rows.append((m["id"], m["feature"], "건너뜀", f"{m['file']} 에서 바꿀 글이 {original.count(m['old'])}번 나온다(1번이어야 함)"))
            bad += 1
            continue
        feats = [m["feature"]]
        tests = sorted({t for f in feats for t in mapping["features"][f]["tests"]})
        mods = sorted({mapping["tests"][t]["file"][:-3].replace("/", ".") for t in tests})
        out = tempfile.NamedTemporaryFile(delete=False, suffix=".jsonl")
        out.close()
        env = dict(os.environ, BAKERY_RESULTS=out.name, BAKERY_TEST_IDS=",".join(tests))
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(original.replace(m["old"], m["new"]))
            p = run([args.python, "manage.py", "test", "--noinput", *mods], env)
        finally:
            with open(path, "w", encoding="utf-8") as f:
                f.write(original)
        fails = []
        for line in open(out.name, encoding="utf-8"):
            r = json.loads(line)
            if r["status"] == "fail":
                fails.append(r["id"])
        os.unlink(out.name)
        clean = run(["git", "diff", "--quiet", "--", m["file"]]).returncode == 0
        caught = bool(fails)
        rows.append((m["id"], m["feature"], "잡았다(FAIL)" if caught else "PASS — 못 잡음",
                     f"{len(fails)}건: {' '.join(fails[:3])}{' …' if len(fails) > 3 else ''}" + ("" if clean else " · 되돌림 확인 필요")))
        if not caught or not clean:
            bad += 1
    print("| 번호 | 기능 | 결과 | 실패한 테스트 |\n|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print(f"[일부러 깨 보기] {len(rows) - bad}/{len(rows)} 잡음")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

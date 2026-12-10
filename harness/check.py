#!/usr/bin/env python
"""하네스 — 기능 ID · 매핑 · 테스트 표준 · 영향 범위 선별 실행.

표준 라이브러리만 쓴다(원본 .venv 3.10 · .venv312 3.12 어디서나 돈다).
명령은 저장소 맨 위에서 실행한다.

  check.py ids                       ID 형식 · 중복 · 누락 · 끊어진 참조 · 폐기 ID 재사용
  check.py mapping --write           tests/ 의 케이스에서 mapping.json 의 테스트 쪽을 다시 만든다
  check.py standards                 테스트 표준 위반(중복 데이터 생성 · 빠진 given/when/then …)
  check.py expected                  tests/expected/ 가 기준점 그대로인지
  check.py select [--base REF] [--files a b] [--explain]
                                     git diff → 파일 → 기능 → 테스트 로 좁혀 그 테스트만 실행
  check.py all                       위 검사 전부 + 전체 회귀 테스트
"""
import argparse
import ast
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS = os.path.join(ROOT, "harness")
MAPPING = os.path.join(HARNESS, "mapping.json")
IDS = os.path.join(HARNESS, "ids.json")
CHECKLIST = os.path.join(ROOT, "notes", "FEATURE_CHECKLIST.md")
TESTS = os.path.join(ROOT, "tests")
EXPECTED = os.path.join(TESTS, "expected")
RESULTS = os.path.join(HARNESS, "results")

F_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
T_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")
F_ANY = re.compile(r"\bF-[A-Z]+-\d{3}\b")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=False)
        f.write("\n")


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


# ───────────────────────── 기능 · 테스트 읽기 ─────────────────────────

def checklist_features():
    """FEATURE_CHECKLIST.md 요약표의 `| F-XXX-NNN |` 줄에서 (ID → 이름)을 읽는다. 중복도 센다."""
    found, dups = {}, []
    with open(CHECKLIST, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\|\s*(F-[A-Z]+-\d{3})\s*\|\s*([^|]+?)\s*\|", line)
            if m:
                if m.group(1) in found:
                    dups.append(m.group(1))
                found[m.group(1)] = m.group(2)
    return found, dups


def test_cases():
    """tests/test_*.py 안의 Case("T-…", covers=(…), …) 호출을 ast로 읽는다. → [(id, covers, file, line)]"""
    cases = []
    if not os.path.isdir(TESTS):
        return cases
    for name in sorted(os.listdir(TESTS)):
        if not (name.startswith("test_") and name.endswith(".py")):
            continue
        path = os.path.join(TESTS, name)
        tree = ast.parse(open(path, encoding="utf-8").read(), path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Case" and node.args:
                a0 = node.args[0]
                if not (isinstance(a0, ast.Constant) and isinstance(a0.value, str)):
                    continue
                cov_node = None
                if len(node.args) > 1:
                    cov_node = node.args[1]
                for kw in node.keywords:
                    if kw.arg == "covers":
                        cov_node = kw.value
                covers = []
                if isinstance(cov_node, (ast.Tuple, ast.List)):
                    covers = [e.value for e in cov_node.elts if isinstance(e, ast.Constant)]
                kws = {k.arg for k in node.keywords}
                cases.append({"id": a0.value, "covers": covers, "file": "tests/" + name,
                              "line": node.lineno, "kws": kws, "nargs": len(node.args)})
    return cases


# ───────────────────────── ids ─────────────────────────

def cmd_ids(_args):
    errors = []
    glossary = load_json(IDS)
    domains, types = set(glossary["domains"]), set(glossary["types"])
    retired = set(glossary.get("retired", []))
    feats, dups = checklist_features()
    mapping = load_json(MAPPING)
    cases = test_cases()

    for d in dups:
        errors.append(f"기능 ID 중복(체크리스트): {d}")
    for fid in feats:
        m = F_RE.match(fid)
        if not m:
            errors.append(f"기능 ID 형식 위반: {fid}")
        elif m.group(1) not in domains:
            errors.append(f"용어 사전에 없는 DOMAIN: {fid}")
        if fid in retired:
            errors.append(f"폐기된 ID 재사용: {fid}")

    mfeats = mapping["features"]
    for fid in feats:
        if fid not in mfeats:
            errors.append(f"누락: 체크리스트의 {fid} 가 mapping.json 에 없다")
    for fid in mfeats:
        if fid not in feats:
            errors.append(f"끊어진 참조: mapping.json 의 {fid} 가 체크리스트에 없다")

    seen = {}
    for c in cases:
        tid = c["id"]
        m = T_RE.match(tid)
        if not m:
            errors.append(f"테스트 ID 형식 위반: {tid} ({c['file']}:{c['line']})")
            continue
        if m.group(1) not in domains:
            errors.append(f"용어 사전에 없는 DOMAIN: {tid}")
        if m.group(3) not in types:
            errors.append(f"용어 사전에 없는 TYPE: {tid}")
        if tid in retired:
            errors.append(f"폐기된 ID 재사용: {tid}")
        if tid in seen:
            errors.append(f"테스트 ID 중복: {tid} ({seen[tid]} · {c['file']}:{c['line']})")
        seen[tid] = f"{c['file']}:{c['line']}"
        primary = f"F-{m.group(1)}-{m.group(2)}"
        if primary not in c["covers"]:
            errors.append(f"{tid}: ID가 가리키는 기능 {primary} 가 covers 에 없다")
        if not c["covers"]:
            errors.append(f"{tid}: covers 가 비었다(검증 대상 기능 ID 누락)")
        for fid in c["covers"]:
            if fid not in feats:
                errors.append(f"끊어진 참조: {tid} 의 covers {fid} 가 체크리스트에 없다")

    # mapping.json 의 테스트 쪽이 소스와 같은가
    expect_tests = {c["id"]: sorted(c["covers"]) for c in cases}
    got_tests = {tid: sorted(v["covers"]) for tid, v in mapping.get("tests", {}).items()}
    if expect_tests != got_tests:
        only_src = sorted(set(expect_tests) - set(got_tests))
        only_map = sorted(set(got_tests) - set(expect_tests))
        diff = sorted(t for t in expect_tests if t in got_tests and expect_tests[t] != got_tests[t])
        errors.append(
            "mapping.json 이 테스트 소스와 어긋났다 "
            f"(소스에만 {len(only_src)} · 매핑에만 {len(only_map)} · covers 다름 {len(diff)}) "
            "→ `check.py mapping --write`")
    # 테스트 없는 기능은 manual 이어야 한다
    covered = {fid for c in cases for fid in c["covers"]}
    for fid, spec in mfeats.items():
        if fid not in covered and not spec.get("manual"):
            errors.append(f"테스트 없음: {fid} (자동 테스트가 없으면 mapping.json 에 manual 과 사유가 있어야 한다)")
        if spec.get("manual") and not spec.get("manual_reason"):
            errors.append(f"{fid}: manual 인데 manual_reason 이 없다")
        files = all_files()
        for g in spec.get("code", []):
            if not any(fnmatch.fnmatch(p, g) for p in files):
                errors.append(f"끊어진 참조: {fid} 의 code '{g}' 에 맞는 파일이 없다")
    return report("ids", errors, f"기능 {len(feats)} · 테스트 {len(cases)}")


def cmd_mapping(args):
    mapping = load_json(MAPPING)
    cases = test_cases()
    tests = {}
    for c in cases:
        tests[c["id"]] = {"covers": sorted(c["covers"]), "file": c["file"]}
    mapping["tests"] = dict(sorted(tests.items()))
    for fid, spec in mapping["features"].items():
        spec["tests"] = sorted(t for t, v in tests.items() if fid in v["covers"])
    if args.write:
        save_json(MAPPING, mapping)
        print(f"mapping.json 갱신: 테스트 {len(tests)}개")
    else:
        print(json.dumps({k: v["tests"] for k, v in mapping["features"].items()}, ensure_ascii=False, indent=1))
    return 0


# ───────────────────────── standards ─────────────────────────

CREATE_PATTERNS = [r"\.add_child\(", r"\.add_sibling\(", r"\bImage\(", r"\.objects\.create\(",
                   r"\bPage\(", r"BreadPage\(", r"BlogPage\(", r"LocationPage\("]


def cmd_standards(_args):
    errors = []
    cases = test_cases()
    for c in cases:
        for need in ("given", "when", "then"):
            if need not in c["kws"]:
                errors.append(f"{c['id']}: Given–When–Then 중 '{need}' 가 없다 ({c['file']}:{c['line']})")
    if os.path.isdir(TESTS):
        for name in sorted(os.listdir(TESTS)):
            if name.startswith("test_") and name.endswith(".py"):
                text = open(os.path.join(TESTS, name), encoding="utf-8").read()
                for pat in CREATE_PATTERNS:
                    for m in re.finditer(pat, text):
                        line = text.count("\n", 0, m.start()) + 1
                        errors.append(f"tests/{name}:{line}: 데이터 생성을 테스트에서 직접 한다({pat}) → tests/support/factories.py 로")
                if "tests.support" not in text and "from .support" not in text:
                    errors.append(f"tests/{name}: 공통 support(fixture · factory · 검증)를 쓰지 않는다")
                for m in re.finditer(r"assertInHTML|assertHTMLEqual|<(div|span|ul|li|a|h[1-6])\b", text):
                    line = text.count("\n", 0, m.start()) + 1
                    errors.append(f"tests/{name}:{line}: HTML 구조에 기대는 확인 — 보이는 글 · 링크 · 상태로 바꾼다")
    sup = os.path.join(TESTS, "support")
    for need in ("fixtures.py", "factories.py", "verify.py", "cases.py"):
        if not os.path.isfile(os.path.join(sup, need)):
            errors.append(f"tests/support/{need} 가 없다")
    return report("standards", errors, f"케이스 {len(cases)}")


# ───────────────────────── expected ─────────────────────────

def file_hash(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cmd_expected(args):
    errors = []
    manifest_path = os.path.join(EXPECTED, "MANIFEST.json")
    if getattr(args, "write", False):
        files = sorted(f for f in os.listdir(EXPECTED) if f != "MANIFEST.json")
        save_json(manifest_path, {f: file_hash(os.path.join(EXPECTED, f)) for f in files})
        print("MANIFEST.json 기록:", len(files), "파일")
        return 0
    if not os.path.isfile(manifest_path):
        errors.append("tests/expected/MANIFEST.json 이 없다(기대값을 아직 기록하지 않았다)")
    else:
        manifest = load_json(manifest_path)
        files = sorted(f for f in os.listdir(EXPECTED) if f != "MANIFEST.json")
        if getattr(args, "write", False):
            save_json(manifest_path, {f: file_hash(os.path.join(EXPECTED, f)) for f in files})
            print("MANIFEST.json 기록:", len(files), "파일")
            return 0
        for f in files:
            if f not in manifest:
                errors.append(f"기록되지 않은 기대값 파일: {f}")
            elif manifest[f] != file_hash(os.path.join(EXPECTED, f)):
                errors.append(f"기대값이 바뀌었다: tests/expected/{f}")
        for f in manifest:
            if f not in files:
                errors.append(f"기대값 파일이 지워졌다: {f}")
    base = getattr(args, "base", None) or "baseline-tests"
    rc, out = git("rev-parse", "--verify", "--quiet", base)
    if rc == 0:
        rc2, out2 = git("diff", "--name-only", base, "--", "tests/expected")
        for f in out2.split():
            errors.append(f"기준점 {base} 뒤에 기대값이 바뀌었다: {f}")
    return report("expected", errors, "기준점 태그 " + (base if rc == 0 else "(아직 없음)"))


# ───────────────────────── 영향 범위 ─────────────────────────

def all_files():
    rc, out = git("ls-files", "--cached", "--others", "--exclude-standard")
    return [p for p in out.split("\n") if p]


def build_graph():
    """파일 → 이 파일이 기대는 파일들. py import · 템플릿 extends/include/load · py 안의 템플릿 문자열."""
    files = [p for p in all_files() if p.startswith("bakerydemo/")]
    fset = set(files)
    py = [p for p in files if p.endswith(".py")]
    tmpl = [p for p in files if p.endswith(".html")]
    by_tmpl_name = {}
    for p in tmpl:
        m = re.search(r"/templates/(.+)$", p)
        if m:
            by_tmpl_name[m.group(1)] = p

    def module_files(mod):
        parts = mod.split(".")
        out = []
        for i in range(len(parts), 0, -1):
            base = "/".join(parts[:i])
            for cand in (base + ".py", base + "/__init__.py"):
                if cand in fset:
                    out.append(cand)
            if out:
                break
        return out

    deps = {p: set() for p in files}
    for p in py:
        try:
            tree = ast.parse(open(os.path.join(ROOT, p), encoding="utf-8").read())
        except SyntaxError:
            continue
        pkg = p.rsplit("/", 1)[0].replace("/", ".")
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    deps[p].update(module_files(a.name))
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    parts = pkg.split(".")
                    parts = parts[: len(parts) - (node.level - 1)]
                    base = ".".join(parts + ([node.module] if node.module else []))
                else:
                    base = node.module or ""
                if base:
                    deps[p].update(module_files(base))
                    for a in node.names:
                        deps[p].update(module_files(base + "." + a.name))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith(".html"):
                t = by_tmpl_name.get(node.value)
                if t:
                    deps[p].add(t)
    libs = {}
    for p in py:
        m = re.search(r"/templatetags/([^/]+)\.py$", p)
        if m:
            libs[m.group(1)] = p
    for p in tmpl:
        text = open(os.path.join(ROOT, p), encoding="utf-8").read()
        for m in re.finditer(r"{%\s*(?:extends|include)\s+[\"']([^\"']+)[\"']", text):
            t = by_tmpl_name.get(m.group(1))
            if t:
                deps[p].add(t)
        for m in re.finditer(r"{%\s*load\s+([^%]+)%}", text):
            for name in m.group(1).split():
                if name in libs:
                    deps[p].add(libs[name])
    return deps


def impacted(changed, deps):
    """changed 파일에 직 · 간접으로 기대는 파일 전부(역방향 닫힘)."""
    rev = {}
    for a, bs in deps.items():
        for b in bs:
            rev.setdefault(b, set()).add(a)
    seen, stack = set(changed), list(changed)
    direct_of = {c: "직접" for c in changed}
    while stack:
        cur = stack.pop()
        for up in rev.get(cur, ()):
            if up not in seen:
                seen.add(up)
                direct_of[up] = "간접"
                stack.append(up)
    return seen, direct_of


def changed_files(base, extra):
    files = set(extra or [])
    if not extra:
        rc, out = git("diff", "--name-only", base) if base else git("diff", "--name-only", "HEAD")
        files.update(p for p in out.split("\n") if p)
        rc, out = git("ls-files", "--others", "--exclude-standard")
        files.update(p for p in out.split("\n") if p)
    return sorted(files)


def plan(base, extra_files):
    mapping = load_json(MAPPING)
    changed = changed_files(base, extra_files)
    full_pat = mapping.get("full_run_patterns", [])
    ignore_pat = mapping.get("ignore_patterns", [])
    reasons, full = [], False
    relevant = []
    for p in changed:
        if any(fnmatch.fnmatch(p, g) for g in ignore_pat):
            continue
        relevant.append(p)
        hit = next((g for g in full_pat if fnmatch.fnmatch(p, g)), None)
        if hit:
            full = True
            reasons.append(f"{p} — 영향 범위를 확정할 수 없는 변경(패턴 {hit}) → 전체 회귀")
    deps = build_graph()
    app_changed = [p for p in relevant if p.startswith("bakerydemo/")]
    imp, how = impacted(app_changed, deps)
    feats = {}
    for fid, spec in mapping["features"].items():
        for g in spec.get("code", []):
            hits = [p for p in imp if fnmatch.fnmatch(p, g)]
            if hits:
                feats.setdefault(fid, set()).update(hits)
    # 테스트 파일이 바뀌면 그 파일의 테스트
    tests = set()
    for fid in feats:
        tests.update(mapping["features"][fid].get("tests", []))
    for p in relevant:
        if p.startswith("tests/support/") or p == "tests/__init__.py":
            full = True
            reasons.append(f"{p} — 모든 테스트가 쓰는 공통 부품 → 전체 회귀")
        m = re.match(r"tests/(test_[a-z_]+)\.py$", p)
        if m:
            tests.update(t for t, v in mapping.get("tests", {}).items() if v["file"] == p)
    for p in app_changed:
        if p not in deps and not any(fnmatch.fnmatch(p, g) for spec in mapping["features"].values() for g in spec.get("code", [])):
            full = True
            reasons.append(f"{p} — 어느 기능에도 매핑되지 않은 앱 파일 → 전체 회귀")
    if not relevant:
        reasons.append("테스트에 영향이 있는 변경이 없다(문서 · 기록 파일만 바뀜)")
    return {"changed": changed, "relevant": relevant, "impacted": sorted(imp), "how": how,
            "features": {k: sorted(v) for k, v in sorted(feats.items())},
            "tests": sorted(tests), "full": full, "reasons": reasons, "mapping": mapping}


def cmd_select(args):
    pl = plan(args.base, args.files)
    m = pl["mapping"]
    print(f"[변경 파일 {len(pl['changed'])} · 관련 {len(pl['relevant'])}] 기준 {args.base or 'HEAD'}")
    for p in pl["relevant"]:
        print("  변경:", p)
    if args.explain or True:
        print(f"[영향 파일 {len(pl['impacted'])}] (직접 + 이 파일에 기대는 파일)")
        for p in pl["impacted"]:
            print(f"  {pl['how'].get(p, '?')}: {p}")
        print(f"[영향받는 기능 {len(pl['features'])}]")
        for fid, hits in pl["features"].items():
            print(f"  {fid} {m['features'][fid].get('name', '')} ← {hits[0]}{' 외 %d' % (len(hits) - 1) if len(hits) > 1 else ''}")
    for r in pl["reasons"]:
        print("  ※", r)
    if args.explain:
        print(f"[선별된 테스트 {len(pl['tests'])}] " + (" ".join(pl["tests"]) if pl["tests"] else "(없음)"))
        print("[전체 회귀 필요]" if pl["full"] else "[선별 실행으로 충분]")
        return 0
    if not pl["tests"] and not pl["full"]:
        print("실행할 테스트가 없다.")
        return 0
    return run_tests(args.python, None if pl["full"] else pl["tests"], pl["full"])


# ───────────────────────── 테스트 실행 ─────────────────────────

def run_tests(python, test_ids, full):
    os.makedirs(RESULTS, exist_ok=True)
    out_path = os.path.join(RESULTS, "latest.jsonl")
    if os.path.exists(out_path):
        os.remove(out_path)
    env = dict(os.environ, BAKERY_RESULTS=out_path)
    mapping = load_json(MAPPING)
    targets = ["tests"]
    if test_ids is not None:
        env["BAKERY_TEST_IDS"] = ",".join(test_ids)
        mods = sorted({mapping["tests"][t]["file"][:-3].replace("/", ".") for t in test_ids if t in mapping["tests"]})
        targets = mods or ["tests"]
    cmd = [python, "manage.py", "test", "--noinput", *targets]
    print("$", " ".join(cmd) + (f"  (BAKERY_TEST_IDS={len(test_ids)}개)" if test_ids is not None else "  (전체 회귀)"))
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().splitlines()
    print("\n".join(tail[-12:]))
    results = {}
    if os.path.exists(out_path):
        for line in open(out_path, encoding="utf-8"):
            r = json.loads(line)
            results[r["id"]] = r["status"]
    wanted = list(mapping["tests"]) if test_ids is None else test_ids
    npass = sum(1 for t in wanted if results.get(t) == "pass")
    nfail = [t for t in wanted if results.get(t) == "fail"]
    nrun = [t for t in wanted if t not in results]
    print(f"[테스트 현황] 통과 {npass} · 실패 {len(nfail)} · 미실행 {len(nrun)} (대상 {len(wanted)}) · 종료코드 {p.returncode}")
    for t in nfail:
        print("  실패:", t)
    for t in nrun[:20]:
        print("  미실행:", t)
    return 0 if (p.returncode == 0 and not nfail and not nrun) else 1


def cmd_all(args):
    rc = 0
    for fn in (cmd_ids, cmd_standards, cmd_expected):
        rc |= fn(args)
    rc |= run_tests(args.python, None, True)
    print("[전체 회귀] " + ("통과" if rc == 0 else "실패 있음"))
    return rc


def report(name, errors, note=""):
    if errors:
        print(f"[{name}] 실패 {len(errors)}건 — {note}")
        for e in errors:
            print("  -", e)
        return 1
    print(f"[{name}] 통과 — {note}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--python", default=sys.executable, help="테스트를 돌릴 Python (기본: 이 명령을 부른 Python)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ids")
    s = sub.add_parser("mapping")
    s.add_argument("--write", action="store_true")
    sub.add_parser("standards")
    s = sub.add_parser("expected")
    s.add_argument("--base", default=None)
    s.add_argument("--write", action="store_true")
    s = sub.add_parser("select")
    s.add_argument("--base", default=None)
    s.add_argument("--files", nargs="*")
    s.add_argument("--explain", action="store_true", help="실행하지 않고 영향 범위와 선별 결과만 보인다")
    s = sub.add_parser("all")
    s.add_argument("--base", default=None)
    args = ap.parse_args()
    fn = {"ids": cmd_ids, "mapping": cmd_mapping, "standards": cmd_standards, "expected": cmd_expected,
          "select": cmd_select, "all": cmd_all}[args.cmd]
    if args.cmd == "all":
        args.write = False
    sys.exit(fn(args))


if __name__ == "__main__":
    main()

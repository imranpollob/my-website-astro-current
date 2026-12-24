#!/usr/bin/env python3
"""Compile, lint and run every code snippet of one Go, Rust, Solidity or blockchain short, and compare its output.

Usage: python3 scripts/lang/check.py <slug>       (exit 1 on any failure)

A short's snippets live in scripts/lang/<slug>/. Go and Rust use different layouts:

Go (go.mod at the top, module example.com/<slug>, go 1.27):
  run/<name>/main.go     a program; `go vet` must pass and it must run
  run/<name>/out.txt     its exact standard output (optional: without it, it only has to exit 0)
  run/<name>/stderr.txt  text its standard error must contain; then a non-zero exit is expected (a panic)
  run/<name>/*_test.go   tests, run with `go test`
  fail/<name>/main.go    code that must NOT build; fail/<name>/err.txt holds text the error must contain

Rust (Cargo.toml at the top, edition 2024, no dependencies):
  examples/<name>.rs     a program; `cargo clippy -- -D warnings` must pass and it must run
  examples/<name>.out    its exact standard output (optional, as for Go)
  examples/<name>.stderr text its standard error must contain; then a non-zero exit is expected (a panic)
  fail/<name>.rs         code that must NOT compile; fail/<name>.err holds text the error must contain

Solidity (foundry.toml at the top, solc 0.8.39; lib/ is linked to ~/.cache/sol-libs, which holds
forge-std, OpenZeppelin Contracts v5.7.0 and the eth-infinitism account-abstraction v0.8.0 EntryPoint;
build output goes to /tmp, not the repo; a Solidity short may also have sims/, checked as below):
  src/*.sol, test/*.t.sol  `forge build` must pass and every test in `forge test` must pass
  fail/<name>.sol        code that must NOT compile; fail/<name>.err holds text the error must contain
  cmd/<name>.sh          a shell command run from the project (cast, forge, chisel, a short anvil session);
  cmd/<name>.out         every non-empty line of it must appear in the command's output (exit code not checked)

Blockchain concept shorts (sims/ at the top). Sims run from sims/ with the shared env ~/.cache/bc-venv
(Python 3.12 + py_ecc 8.0.0, pycryptodome 4.8.0, solders 0.29.0 for Solana), as `python -s` with
PYTHONHASHSEED=0, so a sim can import a helper module from sims/ (a name starting with _ is not run):
  sims/<name>.py         a simulation that computes every number a card shows; it must exit 0, so
                         assert the facts the card states inside it
  sims/<name>.out        its exact standard output (optional: without it, it only has to exit 0)
  cmd/<name>.sh, .out    as for Solidity (for example `cast keccak`, which Python's hashlib lacks)
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(cmd, cwd, env=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=600, env=env)
    return p.returncode, p.stdout, p.stderr


def check_go(d: Path) -> list[str]:
    errs, n = [], 0
    runs = sorted(p for p in (d / "run").glob("*") if p.is_dir()) if (d / "run").exists() else []
    if runs:
        code, out, err = run(["go", "vet", "./run/..."], d)
        if code:
            errs.append(f"go vet failed:\n{out}{err}")
    for r in runs:
        n += 1
        code, out, err = run(["go", "run", f"./run/{r.name}"], d)
        want_err = r / "stderr.txt"
        if want_err.exists():
            if code == 0 or want_err.read_text().strip() not in err:
                errs.append(f"run/{r.name}: expected a failure containing {want_err.read_text().strip()!r}, got exit {code}:\n{err[-600:]}")
        elif code:
            errs.append(f"run/{r.name}: exit {code}:\n{err[-600:]}")
        want = r / "out.txt"
        if want.exists() and out != want.read_text():
            errs.append(f"run/{r.name}: output differs.\n--- want\n{want.read_text()}--- got\n{out}")
        if list(r.glob("*_test.go")):
            code, out, err = run(["go", "test", f"./run/{r.name}"], d)
            if code:
                errs.append(f"run/{r.name}: go test failed:\n{out[-600:]}{err[-600:]}")
    for f in sorted(p for p in (d / "fail").glob("*") if p.is_dir()) if (d / "fail").exists() else []:
        n += 1
        code, out, err = run(["go", "vet", f"./fail/{f.name}"], d)
        if code == 0:
            code, out, err = run(["go", "build", "-o", os.devnull, f"./fail/{f.name}"], d)
        want = (f / "err.txt").read_text().strip() if (f / "err.txt").exists() else None
        if code == 0:
            errs.append(f"fail/{f.name}: it built, but it should fail")
        elif not want or want not in out + err:
            errs.append(f"fail/{f.name}: error text {want!r} not found in:\n{(out + err)[-600:]}")
    return errs, n


def check_rust(d: Path, slug: str) -> list[str]:
    errs, n = [], 0
    env = dict(os.environ, CARGO_TARGET_DIR=f"/tmp/claude-1000/lang-target/{slug}", CARGO_TERM_COLOR="never")
    examples = sorted((d / "examples").glob("*.rs")) if (d / "examples").exists() else []
    if examples:
        code, out, err = run(["cargo", "clippy", "-q", "--examples", "--", "-D", "warnings"], d, env)
        if code:
            errs.append(f"cargo clippy failed:\n{err[-1500:]}")
    for e in examples:
        n += 1
        code, out, err = run(["cargo", "run", "-q", "--example", e.stem], d, env)
        want_err = e.with_suffix(".stderr")
        if want_err.exists():
            if code == 0 or want_err.read_text().strip() not in err:
                errs.append(f"examples/{e.name}: expected a failure containing {want_err.read_text().strip()!r}, got exit {code}:\n{err[-600:]}")
        elif code:
            errs.append(f"examples/{e.name}: exit {code}:\n{err[-600:]}")
        want = e.with_suffix(".out")
        if want.exists() and out != want.read_text():
            errs.append(f"examples/{e.name}: output differs.\n--- want\n{want.read_text()}--- got\n{out}")
    tmp = Path(f"/tmp/claude-1000/lang-target/{slug}/fail")
    tmp.mkdir(parents=True, exist_ok=True)
    for f in sorted((d / "fail").glob("*.rs")) if (d / "fail").exists() else []:
        n += 1
        code, out, err = run(["rustc", "--edition", "2024", "--crate-type", "bin", "-o", str(tmp / f.stem), str(f)], d, env)
        want = f.with_suffix(".err").read_text().strip() if f.with_suffix(".err").exists() else None
        if code == 0:
            errs.append(f"fail/{f.name}: it compiled, but it should fail")
        elif not want or want not in err:
            errs.append(f"fail/{f.name}: error text {want!r} not found in:\n{err[-600:]}")
    return errs, n


SOLC = Path.home() / ".local/share/svm/0.8.39/solc-0.8.39"
SOL_LIBS = Path.home() / ".cache/sol-libs"
REMAPS = ["forge-std/=lib/forge-std/src/", "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/"]


def check_sol(d: Path, slug: str) -> list[str]:
    errs, n = [], 0
    lib = d / "lib"
    if not lib.exists():
        lib.symlink_to(SOL_LIBS)
    tmp = Path(f"/tmp/claude-1000/lang-target/{slug}")
    env = dict(os.environ, FOUNDRY_OUT=str(tmp / "out"), FOUNDRY_CACHE_PATH=str(tmp / "cache"), NO_COLOR="1",
               PATH=f"{Path.home()}/.foundry/bin:{os.environ['PATH']}")
    sols = sorted((d / "src").glob("*.sol")) + sorted((d / "test").glob("*.sol"))
    if sols:
        n += len(sols)
        code, out, err = run(["forge", "build"], d, env)
        if code:
            errs.append(f"forge build failed:\n{(out + err)[-1500:]}")
        elif list((d / "test").glob("*.sol")):
            code, out, err = run(["forge", "test"], d, env)
            if code:
                errs.append(f"forge test failed:\n{(out + err)[-1500:]}")
    for f in sorted((d / "fail").glob("*.sol")) if (d / "fail").exists() else []:
        n += 1
        code, out, err = run([str(SOLC), *REMAPS, "--base-path", ".", "--include-path", "lib", "--bin", str(f.relative_to(d))], d, env)
        want = f.with_suffix(".err").read_text().strip() if f.with_suffix(".err").exists() else None
        if code == 0:
            errs.append(f"fail/{f.name}: it compiled, but it should fail")
        elif not want or want not in out + err:
            errs.append(f"fail/{f.name}: error text {want!r} not found in:\n{(out + err)[-600:]}")
    for c in sorted((d / "cmd").glob("*.sh")) if (d / "cmd").exists() else []:
        n += 1
        code, out, err = run(["bash", str(c.relative_to(d))], d, env)
        want = c.with_suffix(".out")
        if not want.exists():
            errs.append(f"cmd/{c.name}: no {want.name}")
            continue
        missing = [l for l in want.read_text().splitlines() if l.strip() and l.strip() not in out + err]
        if missing:
            errs.append(f"cmd/{c.name}: lines not found: {missing[:3]}\n--- got\n{(out + err)[-800:]}")
    return errs, n


def check_sims(d: Path, with_cmd: bool = True) -> list[str]:
    errs, n = [], 0
    env = dict(os.environ, PATH=f"{Path.home()}/.foundry/bin:{os.environ['PATH']}", PYTHONHASHSEED="0")
    py = str(Path.home() / ".cache/bc-venv/bin/python")
    for f in sorted(p for p in (d / "sims").glob("*.py") if not p.name.startswith("_")):
        n += 1
        code, out, err = run([py, "-s", f.name], d / "sims", env)
        if code:
            errs.append(f"sims/{f.name}: exit {code}:\n{err[-800:]}")
        want = f.with_suffix(".out")
        if want.exists() and out != want.read_text():
            errs.append(f"sims/{f.name}: output differs.\n--- want\n{want.read_text()}--- got\n{out}")
    for c in sorted((d / "cmd").glob("*.sh")) if with_cmd and (d / "cmd").exists() else []:
        n += 1
        code, out, err = run(["bash", str(c.relative_to(d))], d, env)
        want = c.with_suffix(".out")
        if not want.exists():
            errs.append(f"cmd/{c.name}: no {want.name}")
            continue
        missing = [l for l in want.read_text().splitlines() if l.strip() and l.strip() not in out + err]
        if missing:
            errs.append(f"cmd/{c.name}: lines not found: {missing[:3]}\n--- got\n{(out + err)[-800:]}")
    return errs, n


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    slug = sys.argv[1]
    d = ROOT / slug
    if (d / "go.mod").exists():
        errs, n = check_go(d)
    elif (d / "Cargo.toml").exists():
        errs, n = check_rust(d, slug)
    elif (d / "foundry.toml").exists():
        errs, n = check_sol(d, slug)
        if (d / "sims").is_dir():
            e2, n2 = check_sims(d, with_cmd=False)  # check_sol already ran cmd/
            errs, n = errs + e2, n + n2
    elif (d / "sims").is_dir():
        errs, n = check_sims(d)
    else:
        print(f"{slug}: no go.mod, Cargo.toml, foundry.toml or sims/ in {d}")
        return 1
    for e in errs:
        print("FAIL", e)
    if n == 0:
        print(f"{slug}: no snippets found")
        return 1
    print(f"{slug}: {n} snippets, {'all ok' if not errs else f'{len(errs)} failed'}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())

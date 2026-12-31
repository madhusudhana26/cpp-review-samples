#!/usr/bin/env python3
"""Compile the three review-sample programs and verify their behaviour.

Covers inputs shorter than, exactly, and longer than 10 characters:
- service.cpp           (reference)      -> "Processed: " + full input
- service_buggy.cpp     (defect)         -> bare input, silently truncated to 10 chars
- service_optimized.cpp (corrected)      -> restores reference behaviour
Exit code 0 only if every expectation holds.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "service": ROOT / "service.cpp",
    "service_buggy": ROOT / "service_buggy.cpp",
    "service_optimized": ROOT / "service_optimized.cpp",
}
INPUTS = ["abc", "0123456789", "0123456789ABCDEF"]
EXPECT = {
    "service": {s: "Processed: " + s for s in INPUTS},
    "service_buggy": {
        "abc": "abc",
        "0123456789": "0123456789",
        "0123456789ABCDEF": "0123456789",
    },
    "service_optimized": {s: "Processed: " + s for s in INPUTS},
}
VCVARS = Path(r"C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Auxiliary\Build\vcvars64.bat")


def compile_with_gxx(workdir: Path) -> bool:
    if shutil.which("g++") is None:
        return False
    for name, src in SOURCES.items():
        rc = subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", str(src), "-o", str(workdir / name)]).returncode
        if rc != 0:
            print(f"  [FAIL] g++ compile {src.name} (exit {rc})")
            return False
    return True


def compile_with_msvc(workdir: Path) -> bool:
    if not VCVARS.exists():
        return False
    cl_lines = [f'cl /nologo /EHsc /W4 "{src}" /Fe:"{workdir / name}.exe"' for name, src in SOURCES.items()]
    line = f'call "{VCVARS}" >nul && cd /d "{workdir}" && ' + " && ".join(cl_lines)
    rc = subprocess.run(line, shell=True, capture_output=True, text=True).returncode
    if rc != 0:
        print("  [FAIL] MSVC compile step (see CI log)")
        return False
    return True


def main() -> int:
    print("C++ Code Review Samples - compile and behaviour tests")
    workdir = Path(tempfile.mkdtemp(prefix="cpp-review-samples-"))
    try:
        compiler = "g++" if compile_with_gxx(workdir) else ("MSVC (cl)" if compile_with_msvc(workdir) else None)
        if compiler is None:
            print("  [FAIL] no C++ compiler available (g++ or MSVC Build Tools required)")
            return 1
        print(f"  compiler: {compiler}")
        exe = {name: workdir / (name + (".exe" if compiler.startswith("MSVC") else "")) for name in SOURCES}
        passed = failed = 0
        for name in SOURCES:
            for text in INPUTS:
                out = subprocess.run([str(exe[name]), text], capture_output=True, text=True).stdout
                want = EXPECT[name][text]
                ok = out == want
                passed += ok
                failed += not ok
                tag = "PASS" if ok else "FAIL"
                detail = f'len={len(text):2d} input="{text}" expected="{want}" got="{out}"'
                print(f"  [{tag}] {name:18s} {detail}")
        print(f"checks: {passed} passed, {failed} failed")
        return 0 if failed == 0 else 1
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())

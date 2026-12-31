# AI-assisted Modern C++ Code Review Samples

**Target repository: `madhusudhana26/cpp-review-samples` (rename from `cpp-microservice-demo` pending).**

Three single-file C++ console programs used as a small, honest demonstration of a **code-review workflow**: a reference implementation, a version containing a realistic defect, and the corrected version. The code was written with AI assistance (Cursor) under the author's direction and review; it is original — no third-party snippets or framework code are included (verified by inspection; MIT license below).

> **What this is not:** despite the current repository name (`cpp-microservice-demo`), this is **not a microservice** and demonstrates no microservice, distributed-system or networking architecture. There is no networking, IPC, HTTP, middleware, build system beyond CI, or production scope here — only three standalone programs. The rename to `cpp-review-samples` is pending.

## The review exercise

| File | Role | Behaviour |
|---|---|---|
| `service.cpp` | Reference implementation | Returns `"Processed: " + input` — full input preserved at any length |
| `service_buggy.cpp` | Contains the defect under review | Silently truncates input to 10 characters (`substr(0, 10)`) and drops the `"Processed: "` prefix — data loss with no length contract and no error |
| `service_optimized.cpp` | Corrected version | Restores the reference behaviour exactly (full input, prefix preserved) — this is the reviewed fix |

The exercise: read `service_buggy.cpp`, identify the defect (silent truncation without a length contract — inputs longer than 10 characters lose data), compare with `service.cpp`, and confirm the fix in `service_optimized.cpp`. The behaviour tests below prove the fix mechanically.

## Build and run

Each file is standalone and compiles with any C++ compiler. Each program takes an optional command-line argument (default demo value `hello`):

```bash
g++ -std=c++17 -Wall -Wextra service.cpp -o service && ./service "0123456789ABCDEF"
```

## Tests

```bash
python tests/run_tests.py
```

The test harness compiles all three programs (g++ on PATH, or MSVC Build Tools on Windows) and verifies each against inputs of 3, 10 and 16 characters:

- reference and corrected versions must echo the full input for every length;
- the buggy version must show the defect — truncation at 10 characters.

Actual result (2026-12-30, local, MSVC `cl /W4`): **9/9 checks passed, exit 0**. CI repeats the same script on every push (ubuntu-latest, g++).

## Limitations

- Console programs only — no service, network or process boundary.
- The "bug" is a data-loss logic defect, not a crash; the tests are behaviour assertions, not a unit-test framework.
- `std::string` truncation is byte-based, not UTF-8-aware.
- Intentionally minimal: this repository demonstrates a review pattern with provable behaviour, not production C++ practice.

## License

MIT — see `LICENSE`. The code is the author's own work, written with AI assistance as disclosed above; no third-party code is included.

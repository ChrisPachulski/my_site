---
title: "Say Only What the Runs Prove: Recask, a Rosetta in Reverse"
date: 2026-11-06T05:00:00.000Z
excerpt: "Recask turns Mac programs built only for Apple silicon into native Intel ones. For one evening its README said 'Proved against native' while fifteen of its 26 test beds could fail and still exit 0. The fix was a 31-line gate, then a showcase that claims only what the runs show."
---

# Say Only What the Runs Prove

Rosetta 2 lets a Mac with Apple silicon run Intel apps. It does not run the other way. Hand an Intel Mac a program built only for arm64 and it answers `Bad CPU type in executable`, "and that is the end of it," as the README puts it.

Recask is my argument with that sentence. It's a static recompiler: it takes an arm64 Mac program, lifts every function to C, compiles the C for x86-64, and links one native executable. As of the merge on November 5 (`2233477`), it runs LLVM's official clang 23, which LLVM publishes for Apple silicon only, and Hex 3.3.0, a dictation app released only for Apple silicon, on my Intel iMac.

Most of this post is about the evening of November 2, three days before that showcase, when the README claimed more than the tests could back up.

## The take, first

On November 2 at 18:14 I rewrote the README to "lead with what Recask proves" (`5a583c6`). The new feature list said **"Proved against native."** It also said "Close to native speed" and "Loud stops, never quiet guesses." 166 lines further down, the same file said this:

> Most bed runners exit 0 even when a case fails, so read the summary lines: `run_beds.py` exits 1 only when a bed exits nonzero.

Read together, they describe a test suite that could report green over a mismatch, sold as proof.

Six hours and forty-one minutes later, commit `02ab064` said it in one line: *"Fifteen of the 26 beds printed failing verdicts and still exited 0, so run_beds.py could report success over a MISMATCH."* The core of the fix was a 31-line file. Two commits later came the rule I now hold everything public about the project to, as a commit title: *Show two arm64-only programs and say only what the runs prove.*

## How it works, at README depth

The README's tagline is the short version: *"The arm64 code never runs. Its x86-64 translation does."* The long version is six steps, all driven by `sbt/gdyld.py`:

1. **Load.** Read the executable and its arm64 dylibs in dyld's load order. Anything under `/usr/lib/` or `/System/` is a host library, so the translated program calls the Intel Mac's own copy.
2. **Link.** Apply the rebases and binds and write each image's memory to `image<k>.bin`.
3. **Lift.** `sbt/recompile.py` turns each arm64 function into one C function that reads and writes a CPU-state struct: `X[31]`, `SP`, the four NZCV flags and `V[32]`.
4. **Bridge.** Calls into macOS get a generated bridge from the Apple arm64 calling convention to the x86-64 one, typed from the SDK header's prototype (or swiftc's signature for Swift). Calls with special rules, like `printf` and `objc_msgSend`, get hand-written ones.
5. **Build.** clang compiles the lifted chunks for x86-64 at `-O2` and links one executable, `translated`.
6. **Run.** `translated` maps the guest images at fixed addresses from `0x200000000`, binds the host imports, runs the initializers, and calls `main`.

Most of what it can't translate becomes a loud stop: a `FATAL:` line and exit status 70. (The exceptions are in `docs/limits.md`, and they matter later.) The hard part is indirect branches. A `br` through a jump table only gets decoded when the table's base, its entries and a bound on the index are proven on every path to it. When that fails, every instruction word of the function is lifted and the branch becomes a switch over all of them. Correct, and slow.

## What a bed is

The README's definition: "A bed is a test runner under `tests/` (the instruction-level ones are in `sbt/`)." Most beds build each test program for arm64 and for x86-64, translate the arm64 build, and compare its stdout and exit status with the native run. The instruction-level beds compare lifted snippets with the Unicorn emulator. There are 26 beds, and `tools/run_beds.py` runs them four at a time and exits 1 if any bed does.

That last clause was the whole problem. `run_beds.py` trusted exit codes, and fifteen of the runners printed their verdicts (MATCH, MISMATCH, TRANSLATE-FAIL) and then exited 0 whatever they said. So "26/26 beds" in a commit message meant 26 processes exited 0. Commit `8e9f577`, which translated clang and MLX less than an hour and a half before the gate landed, reports *"Gates: 26/26 beds, verdict tallies identical to main."* Someone read the tallies, to be fair. The README still called it proof.

## The gate

Each of those fifteen now ends by calling `sbt/gate.py`. The heart of it:

```python
TIMEOUT = -999                                                     # exit status the runners record for a timed-out run
TIMEOUT_TEXT = "TIMEOUT\n"                                         # how stdout+exit text runners end a timed-out run
PASS = {"MATCH", "LOUD-OK", "LIMIT", "LIMIT-FIXED", "PASS", "OK"}  # LIMIT: a listed limit that shows (docs/limits.md)

def same(got: tuple | str, want: tuple | str) -> bool:
    """True when two runs agree and neither timed out: (exit, stdout, ...) tuples, or stdout+exit texts."""
    if isinstance(got, str): return got == want and not got.endswith(TIMEOUT_TEXT)
    return TIMEOUT not in (got[0], want[0]) and (got[0], got[1]) == (want[0], want[1])
```

A bed exits 1 unless every case passes or is a known gap listed with its reason. There are exactly two, both in `m5b_cb` and both already in `docs/limits.md`: `c1_cfuncs` (a variadic function with no bridge, `CFStringCreateWithFormat`) and `c5_fts` (`fts_open` stores the bridge, not the guest's comparator). If a known gap starts passing, the gate line says to drop it from the list.

The `same` function fixes the other hole. Before it, a hang agreed with a hang. In the commit's words, "a Swift program whose native and translated runs both hang is not a MATCH." (Two programs that both never finish are, technically, in perfect agreement.)

In fairness, the commit records no buried regression: "All 26 beds pass under the new gate on the Intel iMac." What changed is that the next one has nowhere to hide.

The same push fixed a cousin (`0fcbb5a`): compiled chunks were cached by flags and source text only, "so an Xcode, Command Line Tools or SDK update could serve objects another compiler built."

## The README, rewritten against the runs

`596c0ec` took the three claims back out. In its own words, the features "no longer claim 'close to native speed' or 'never quiet guesses'":

- "Close to native speed" became **"SQLite's suite takes 1.5 times as long as a native build; the translated clang takes 3.3 times as long as Apple's native clang to compile SQLite."** 1.5x is a fine number. "Close to native" is an instruction for how to feel about it.
- "Loud stops, never quiet guesses" now pointed to `docs/limits.md` for "the known gaps that change output instead." The old claim was false by the repo's own docs. When the host stores a guest callback and the guest reads the pointer back, it gets the bridge's address: "Calls through it work; comparing it with the original function does not." That's a quiet wrong answer, written down.
- "Proved against native" became "Tested against native," plus "a bed exits 1 on any mismatch," which was now true.

Two days later `db9c20d` did the same thing to MLX. The earlier wording leaned on MLX refusing to build for Intel Macs. It does refuse by default, but it builds natively with `MLX_ENABLE_X64_MAC`, so the README now says the MLX run "shows correctness, not necessity."

## What the runs show

Numbers are from the README unless a commit is named, on an Intel iMac with a Core i9-10910 and an AMD Radeon Pro 5700. Each example has a script under `examples/` that checks the result.

- **LLVM's clang 23.1.4.** 23.3M instructions, 0 unsupported (`8e9f577`). The translation takes about 45 minutes and 24 GB of memory. The translated clang builds the SQLite 3.54.1 shell, and from the same preprocessed source its objects are byte-identical to the ones clang 23 writes running natively on Apple silicon. (My notes add the fine print: that holds when you compile without `-isysroot`, which stamps the SDK version.)
- **SQLite.** Byte-identical output on suite.sql, in memory and on disk (200,000 inserts, an index, window functions, JSON, FTS5, R*Tree and more), byte-identical on a recursive Mandelbrot query, and the same verification hash from SQLite's own `speedtest1`.
- **Apple's MLX 0.32.4, CPU backend.** A small network trains on a three-arm spiral. Loss falls from 1.4647 to 0.1750 over 400 steps and accuracy reaches 0.9667, identical to the last printed digit. MLX's float16, float64 and complex kernels hold about 5,600 instructions Recask would stop on. The program never reaches them.
- **Hex 3.3.0.** It starts its local API and its workers, opens its main window and overlay panels, and draws its first-run screen with the AMD GPU. The README's screenshot comes from a small library loaded into the app that reads each Metal layer's first frame from the GPU texture. The translation leaves 661 instructions Recask stops on if they run. None ran.

Hex found bugs the beds hadn't (`1838f13`). The Objective-C header scans had `OBJC_PROTOCOL_DECL` (13) and `OBJC_PROPERTY_DECL` (14) swapped, so `@protocol` methods and property setters were never read. Blocks with no signature of their own, which Rust's `block2` makes, needed the block type the SDK header declares. And the reference itself was wrong: "Unicorn 2.1.4 compares the narrow signed min/max unsigned," so those instruction tests now check memory against the ARM manual instead. A differential test against a buggy oracle just agrees with the bug, very consistently.

## Measured speed

suite.sql takes 0.5 s as a native x86-64 build and 0.76 s translated, about 1.5 times as long, whether Apple clang 17 or clang 21 built the arm64 input. With profile-guided chunks and thin LTO it's 0.68 s.

It wasn't always. Commit `694e03b` found that clang 21 schedules a load between SQLite's bound check and its jump-table lookup, so the `br` in the bytecode loop went undecoded and the whole loop fell back to the every-word switch. Fixing the decoder took translated suite.sql from 3.0 s to 1.37 s on clang-21 input, and undecoded-branch functions in `sqlite3` from 16 to 2. Later work took the README's figure from 0.95 s to 0.76 s (`2f5ce8f`).

The translated clang compiles `sqlite3.i` in 57 s. Apple's native clang 17 takes 17 s. That's where the 3.3x comes from, and the README flags the catch itself: Apple's is "a different version."

Translating is slow too: about two minutes for `sqlite3`, about 45 minutes each for clang and for Hex (5.3 GB of memory for Hex).

## What I'm not claiming

- **One machine.** Every Intel-side number above comes from one iMac, and the lifted code needs Haswell (2013) or newer.
- **Hex's bar is low.** The script passes when Hex is still running after 30 seconds and one of its windows drew pixels. "Dictation itself is not exercised." It opens and draws, and that's the whole claim.
- **No code made at run time.** A JIT, or any branch outside the translated images and the known bridges, stops with `FATAL: indirect branch to an unmapped target`.
- **Only the load graph.** `dlopen` of any other arm64 file returns `NULL`. The input must be a thin arm64 Mach-O with an `LC_MAIN` entry point.
- **Two known gaps.** The variadic function without a bridge and callback pointer identity are listed, gated and still open. SVE and SME instructions stop if they run, and some half-precision instructions have no lifter case.

## The shape of it

The bug that bothered me was in the README: a word the harness had no way to back up, over a harness that would have said "26/26" across a mismatch. Writing "proved" is easy. Making a bed exit 1 when the proof fails took a 31-line gate, and I wrote the word first.

So the rule is the commit title: say only what the runs prove. A number with its machine, a "byte-identical" with its fine print, a showcase with its pass bar written next to it. If the run doesn't show it, the README doesn't say it.

Cheers,
Chris

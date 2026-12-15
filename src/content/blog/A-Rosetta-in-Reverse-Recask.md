---
title: "A Rosetta in Reverse: Recask Runs Apple-Silicon-Only Programs on an Intel Mac"
date: 2026-11-06T05:00:00.000Z
excerpt: "Recask is a static recompiler: it turns a Mac program built only for arm64 into a native x86-64 executable. Today it runs LLVM's Apple-silicon-only clang, Apple's MLX and the dictation app Hex on my Intel iMac, checked against native runs."
---

# A Rosetta in Reverse

*Update, Dec 2026: the repo has 35 test beds now, not 26. Since this post, half-precision `fcmp`, `fcmpe`, `scvtf` and `ucvtf` lift and match Unicorn, the two `m5b_cb` gaps are closed, and the output directory can move.*

Rosetta 2 lets a Mac with Apple silicon run Intel apps. It does not run the other way. Hand an Intel Mac a program built only for arm64 and it answers `Bad CPU type in executable`, "and that is the end of it," as Recask's README puts it.

I have an Intel iMac (Core i9-10910, AMD Radeon Pro 5700), and real software ends that way on it. LLVM publishes its macOS release of clang 23.1.4 for Apple silicon only. Hex 3.3.0, an MIT-licensed dictation app, ships an arm64 executable and nothing else. Recask takes a program like that and produces a native x86-64 one.

The name is a whisky joke, and the README tells it straight: "A whisky moved into a new cask to finish keeps its spirit and takes on new wood. Recask moves a program to a new CPU: the same program, finished in new instructions."

## The take, first

Recask translates ahead of time and doesn't emulate. The README's tagline is the whole design: *"The arm64 code never runs. Its x86-64 translation does."* It lifts every arm64 function in the program and its arm64 dylibs to C, compiles that C for x86-64, and links one executable that calls the Intel Mac's own system libraries. By the time the program starts, its arm64 code is gone.

That buys speed: SQLite's test script runs in about 1.5 times its native time. It also makes the work checkable, because the output is an ordinary program you can diff against a native build, and most of the test suite does exactly that. The price is that anything the program writes while it runs, like a JIT, is out of reach, and translating a large program takes the better part of an hour.

## What using it looks like

Setup is a Python environment and one build script. You need an Intel Mac from Haswell (2013) or newer, since the lifted code is compiled with AVX2, FMA, BMI1, BMI2 and friends; Xcode Command Line Tools; Python 3.9 or newer with capstone, libclang and unicorn; and CMake for the guest C++ runtime. `guestrt/build.sh` downloads the LLVM 20.1.8 source, checks its SHA-256, and builds arm64 libc++, libc++abi and libunwind, which get translated along with any C++ or Objective-C program.

Then the README's hello world. Build a C file for arm64 only:

```sh
clang -arch arm64 -isysroot "$(xcrun --show-sdk-path)" -O1 hello.c -o hello
sbtenv/bin/python tools/translate.py hello out
```

The translator prints a build report, and on success the last line ends in `unsupported instructions: 0 | build error: none`. Then:

```console
$ out/translated a b
hello from arm64, 2 args
```

The README's warnings: the first translation in a checkout is slower (it builds a Swift signature database), the output directory can't move, and `--ui-guard-off` is the only option. By default a translation is headless, and AppKit, Metal and window-server calls stop before they run.

Here's the SQLite demo from the repo, recorded on the iMac: the arm64-only shell gets refused, gets translated, then runs a Mandelbrot query.

![On an Intel iMac: an arm64-only sqlite3 is refused with Bad CPU type, translated, then runs a Mandelbrot query](/img/recask/sqlite.gif)

## How it works

`sbt/gdyld.py` drives a translation in six steps:

1. **Load.** Read the executable and its arm64 dylibs in dyld's load order. Anything under `/usr/lib/` or `/System/` is a host library, so the translated program calls the Intel Mac's own copy. A dependency with an x86-64 slice runs natively.
2. **Link.** Apply the rebases and binds and write each image's memory to `image<k>.bin`.
3. **Bridge.** Calls into macOS get a generated bridge from the Apple arm64 calling convention to the x86-64 one, typed from the SDK header's prototype (or swiftc's signature for Swift). Calls with special rules, like `printf` and `objc_msgSend`, get hand-written ones.
4. **Lift.** `sbt/recompile.py` turns each arm64 function into one C function that reads and writes a CPU-state struct: `X[31]`, `SP`, the four NZCV flags and `V[32]`.
5. **Build.** clang compiles the lifted chunks for x86-64 at `-O2`, through an object cache keyed by compiler version, SDK build, flags and source, and links one executable, `translated`.
6. **Run.** `translated` maps the guest images at fixed addresses from `0x200000000`, binds the host imports, registers the Objective-C classes and Swift records, runs the initializers, and calls `main`.

Guest Objective-C classes join the host runtime, guest blocks become host blocks, and C++ exceptions unwind. Most of what it can't translate becomes a loud stop: a `FATAL:` line and exit status 70. The exceptions are listed in `docs/limits.md`.

The hardest part is indirect branches. A `br` through a jump table only gets decoded when the table's base, its entries and a bound on the index are proven on every path to it. When that fails, every instruction word of the function is lifted and the branch becomes a switch over all of them. Correct, and slow.

## What it runs today

Four programs, each with a script under `examples/` that downloads its inputs at pinned hashes and checks the result. Numbers are from the README unless a commit is named.

- **Hex 3.3.0.** It starts its local API, its workers and its update check, opens its main window and overlay panels, and draws its first-run screen with the AMD GPU. The translation leaves 661 instructions Recask stops on if they run. None ran.
- **LLVM's clang 23.1.4.** 23.3M instructions, 0 unsupported (`8e9f577`). The translated clang builds the SQLite 3.54.1 shell, and from the same preprocessed source its objects are byte-identical to the ones clang 23 writes running natively on Apple silicon. (The script keeps `-isysroot` off the compile step, because it "stamps the SDK version into the object.")
- **SQLite.** Byte-identical output to a native x86-64 build on suite.sql, in memory and on disk (200,000 inserts, an index, window functions, JSON, FTS5, R*Tree and more), byte-identical on the Mandelbrot query, and the same verification hash from SQLite's own `speedtest1`.
- **Apple's MLX 0.32.4, CPU backend.** A small network trains on a three-arm spiral. Loss falls from 1.4647 to 0.1750 over 400 steps and accuracy reaches 0.9667, identical to the last printed digit on Apple silicon. MLX also builds natively for Intel with `MLX_ENABLE_X64_MAC`, so the README calls this one what it is: it "shows correctness, not necessity."

![Hex's first-run screen, translated, on an Intel iMac](/img/recask/hex.png)

That's Hex, translated, on the iMac, captured by `examples/hex/framegrab.m` straight from the GPU texture.

## How fast

suite.sql takes 0.5 s as a native x86-64 build. The README's translated figure on October 28 tells the story of one day:

- Morning (`2c30bc1`): 1.3 s when Apple clang 17 built the arm64 input, 3.0 s when clang 21 did.
- Noon (`2968f93`): 1.3 s to 1.4 s for both. Clang 21 schedules a load between the bound check and the jump-table lookup, so the bytecode loop's `br` had gone undecoded; undecoded-branch functions in `sqlite3` went from 16 to 2 (`694e03b`).
- Evening (`675a91e`): 0.95 s, once calls between lifted functions kept callee-saved registers in C locals instead of the CPU struct (the AAPCS64 register contract).
- Night (`2f5ce8f`): 0.76 s, about 1.5 times native.

With a profile from speedtest1's SQL and ThinLTO (`GDYLD_PGO`, `GDYLD_LTO=thin`) it's 0.68 s.

The translated clang compiles `sqlite3.i` in 57 s. Apple's native clang 17 takes 17 s, and the README flags that it's "a different version," so the 3.3x is a rough ratio. Translating is the slow part: about two minutes for `sqlite3`, about 45 minutes and 24 GB of memory for clang, about 45 minutes and 5.3 GB for Hex.

## How it's tested

"A bed is a test runner under `tests/` (the instruction-level ones are in `sbt/`)." Most of the 26 beds build each test program for arm64 and for x86-64, translate the arm64 build, and compare stdout and exit status with the native run. The instruction-level beds compare lifted snippets with the Unicorn emulator. `tools/run_beds.py` runs them four at a time and exits 1 if any bed does.

That last clause used to be weaker than it looked. Commit `02ab064`: *"Fifteen of the 26 beds printed failing verdicts and still exited 0, so run_beds.py could report success over a MISMATCH."* Meanwhile the README had just started saying "Proved against native." The fix was `sbt/gate.py`, 31 lines: a bed exits 1 unless every case passes or is a known gap listed with its reason, and a run that timed out never matches another, so "a Swift program whose native and translated runs both hang is not a MATCH." (Two programs that both never finish are, technically, in perfect agreement.) No buried regression turned up; all 26 beds passed under the new gate. Two commits later, `596c0ec` took "close to native speed" and "never quiet guesses" out of the README, under the title *say only what the runs prove.*

## How I work on it

I edit on my personal Mac and build and run the beds on the Intel iMac over SSH. My notes record that screenshots don't work over SSH (macOS privacy permissions), and the Hex check reads frames from the GPU, which needs no Screen Recording permission.

Some work lands on short named branches merged into main. October 28 alone had six: `zone-slots`, `hoist-base`, `abi-trust`, `leaf-direct`, `rc-skip` and `pgo`. The commit messages and README carry the measurements, so the speed history above comes from `git log`, not memory.

Real programs find what the beds don't. Getting Hex up (`1838f13`) turned up Objective-C header scans with `OBJC_PROTOCOL_DECL` (13) and `OBJC_PROPERTY_DECL` (14) swapped, so `@protocol` methods and property setters were never read. It also turned up a wrong reference: "Unicorn 2.1.4 compares the narrow signed min/max unsigned," so those instruction tests now check memory against the ARM manual. A differential test against a buggy oracle just agrees with the bug, very consistently.

For a misbehaving translation, `GDYLD_CRASH_TRACE=1` prints a host backtrace and `GDYLD_STOP_AT_IMPORT=name` stops before a named import runs.

## Try it

After setup, each example is one script:

- `examples/sqlite/run.sh` builds SQLite for arm64 and for x86-64, translates the arm64 builds, and exits 1 if any output differs.
- `examples/clang/run.sh` runs on either kind of Mac. On Apple silicon it runs clang natively and prints the hashes to compare with an Intel run.
- `examples/mlx/run.sh` needs `cmake` and `git`, and compares the training run with `expected.txt`, recorded on Apple silicon.
- `examples/hex/run.sh` refuses to run on Apple silicon ("open the release itself"). It passes when Hex is still running after `HEX_SECONDS` (30 by default) and one of its windows drew pixels.

The license note matters: "You need the right to run any program you translate."

## What's not done

- **One machine.** Every Intel-side number above comes from one iMac.
- **Hex's bar is low.** It opens and draws. "Dictation itself is not exercised."
- **No code made at run time.** A JIT, or any branch outside the translated images and the known bridges, stops with `FATAL: indirect branch to an unmapped target`.
- **Only the load graph.** `dlopen` of any other arm64 file returns `NULL`, and the input must be a thin arm64 Mach-O with an `LC_MAIN` entry point.
- **Two known gaps.** A guest that reads back a callback pointer it gave the host gets the bridge's address: "Calls through it work; comparing it with the original function does not." A variadic host function with no hand-written bridge, like `CFStringCreateWithFormat`, stops when called. Both are listed failures in the `m5b_cb` bed.
- **Instructions.** SVE and SME stop if they run, and half-precision `fcmp`, `fcmpe`, `scvtf` and `ucvtf` have no lifter case. MLX's float16, float64 and complex kernels hold about 5,600 instructions Recask stops on; the spiral program never reaches them.

## The shape of it

Rosetta goes one direction. Recask goes the other, ahead of time, on one Intel iMac. It runs a compiler, a database, an ML framework and a GUI app today, at 1.5 times native on SQLite's suite, and it tells you, loudly, where it stops. That's the pitch, and it's what the runs show.

Cheers,
Chris

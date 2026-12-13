# Jaguar LLAPI timing and CDC work — 3 December 2026

## Observed starting point

Both projects compile and produce RBF files, but neither is an accepted candidate.
The original two-port integration already failed setup timing before the three
controller-profile phases:

| Source | Single worst setup | Dual worst setup | Evidence |
|---|---:|---:|---|
| `1d6e09f9175ef0ef0defdb9845df0f43c24cdbcc` | -11.571 ns | -11.428 ns | [Run 46620607881](https://github.com/MiSTer-LLAPI/Jaguar_MiSTer/actions/runs/46620607881) |
| `6c6b1fdc8d1bbfa9b193e34b40a35276d7b3691e` | -12.526 ns | -11.734 ns | [Run 46988161061](https://github.com/MiSTer-LLAPI/Jaguar_MiSTer/actions/runs/46988161061) |

The compared builds use Quartus 20.1.1 Build 720 Lite, the same pinned container,
seed 1, and unchanged original QSF/SDC, PLL, Tom/arbiter and Butch RTL. Their worst
paths terminate in Butch response registers. This establishes that setup failure
predates the profile extension. It does not exclude placement/routing effects
from the extra LLAPI logic or establish equivalence to the upstream board build.

The physical CDC reporter stopped before recording any data paths, with an
`internal object ... not an object of type path` error. That is a reporter failure,
not an observed violation of the 8 ns routed-path bound.

## CDC reporter repair

The reporter consumes opaque path, point and register objects within their owning
collection traversal. Helpers return only names and numeric values. The test in
`tests/test_cdc_api.tcl` exercises that pattern and failure cases with synthetic
objects; the small fitted Quartus fixture separately tests the actual API.

The production contract remains 50 data paths, four token paths, 116 control
setup/hold checks and 54 net pairs at every available operating condition. The
8 ns bound, conservative capture margins and original clock constraints remain
unchanged. Missing or partial evidence still rejects a candidate.

## Narrow Butch transformation

The DSA decoder contains 33 independent `if` guards over `din[15:8]`: 31 individual
opcodes and the groups `40..44` and `F0..F4`. They are disjoint. They are rewritten
as a normal `case`, with an empty default. Every command body and all code outside
the selection are preserved byte for byte, including assignment order and the
handlers before and after the decoder.

No state, clock, enable, cycle, session lookup or response value is added or
changed. There are no `casex`, `casez`, synthesis exclusivity directives or new
timing exceptions. This expresses a common selector explicitly for synthesis;
its effect on the fitted circuit must be measured, not assumed.

The source boundary checker does not permit arbitrary Butch edits. It reconstructs
this one transformation from the hash-checked preparation base and compares the
entire resulting file. The workflow additionally runs:

- All 65,536 four-state eight-bit opcode patterns, including 256 binary opcodes.
- A differential simulation of the original and modified Butch: 8,711 commands
  over 111,303 cycles, with three media/TOC contexts.
- Comparison of 21 outputs, 162 registers and 612 array elements after each clock.
- Non-vacuous TOC response/error assertions, index boundaries, pending operations,
  reset, cancellation and overlapping bus activity.

The differential test uses the same behavioral RAM model in both instances.
It is a logic regression, not a vendor timing simulation or a physical CD test.

## Acceptance and next evidence

The workflow first checks source scope, functional simulations and the Tcl
regression, then fits the isolated real bridge. Only after that succeeds does it
compile Single and Dual. Each complete Jaguar fit must still pass the original
five-category timing gate and its own complete physical CDC gate.

The reporter also retains `core_setup_top50.rpt` at the initial operating
condition, with up to 50 distinct endpoints, to diagnose more than the single
worst path from the standard report. It is additional evidence, not a relaxation
of acceptance criteria.

No improved routed timing or hardware compatibility is claimed by this source
change. Check the exact new Actions run and its `BUILD.json`, `TIMING.json` and
`cdc/CDC.json` before promoting any binary. This workflow does not publish to
Update All; physical controller and MiSTer testing remain pending.

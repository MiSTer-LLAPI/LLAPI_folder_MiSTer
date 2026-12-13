# N64 LLAPI 1.2 rumble — experimental

These normal and Turbo builds are published for experimental testing. Physical controller, adapter and game validation remains pending.

| Variant | Compilation | Multicorner timing | Candidate acceptance | Source | Actions run |
|---|---|---|---|---|---|
| normal | Passed | Failed or incomplete | Rejected | [cf16882c](https://github.com/MiSTer-LLAPI/N64_MiSTer/tree/cf16882cd4bd52642d9c3320d3f62d615c254b2f) | [47183640245](https://github.com/MiSTer-LLAPI/N64_MiSTer/actions/runs/47183640245) |
| turbo | Passed | Failed or incomplete | Rejected | [41a90ba1](https://github.com/MiSTer-LLAPI/N64_MiSTer/tree/41a90ba1d386eb31d9ce291d3d96148e353765ca) | [47183768407](https://github.com/MiSTer-LLAPI/N64_MiSTer/actions/runs/47183768407) |

Each variant retains its original BUILD.json, TIMING.json, compiler logs, settings and timing reports. The manifest pins every included file by size and SHA-256. Experimental publication does not change any original acceptance result.

## Normal

Menu file: `N64_LLAPI12_Rumble_Experimental_20261203.rbf`.

Recorded worst slacks (ns): setup: -10.415; hold: -0.236; recovery: 2.943; removal: 0.382; minimum pulse width: 0.444. See the original receipt for coverage and completeness.

Original timing rejection reasons:

- Global setup slack -10.415 ns
- Global hold slack -0.236 ns
- Global setup slack -9.831 ns
- Global hold slack -0.092 ns
- Global setup slack -6.183 ns
- Global hold slack -0.181 ns
- Global setup slack -4.953 ns
- Global hold slack -0.173 ns
- Slow 1100mV 100C Model: setup slack -10.415 ns
- Slow 1100mV 100C Model: hold slack -0.236 ns
- Slow 1100mV -40C Model: setup slack -9.831 ns
- Slow 1100mV -40C Model: hold slack -0.092 ns
- Fast 1100mV 100C Model: setup slack -6.183 ns
- Fast 1100mV 100C Model: hold slack -0.181 ns
- Fast 1100mV -40C Model: setup slack -4.953 ns
- Fast 1100mV -40C Model: hold slack -0.173 ns

## Turbo

Menu file: `N64_80MHz_LLAPI12_Rumble_Experimental_20261203.rbf`.

Recorded worst slacks (ns): setup: -6.652; hold: 0.016; recovery: 2.928; removal: 0.437; minimum pulse width: 1.041. See the original receipt for coverage and completeness.

Original timing rejection reasons:

- Global setup slack -6.652 ns
- Global setup slack -6.171 ns
- Global setup slack -3.377 ns
- Global setup slack -2.680 ns
- Slow 1100mV 100C Model: setup slack -6.652 ns
- Slow 1100mV -40C Model: setup slack -6.171 ns
- Fast 1100mV 100C Model: setup slack -3.377 ns
- Fast 1100mV -40C Model: setup slack -2.680 ns

## Testing

Select RumblePak for the emulated controller in the N64 menu. Check rumble-capable games on P1, P2, P2 alone, simultaneous players, OSD open/close, reset and reconnect, while confirming that buttons and analogue input remain responsive.

The implementation refreshes finite constant-jolt commands while rumble is asserted. Stopping requests relies on adapter firmware expiry; a completed serial command does not prove physical motor operation. Existing mixed LLAPI/USB feedback mapping and physical SNAC routing are not validated by these builds.

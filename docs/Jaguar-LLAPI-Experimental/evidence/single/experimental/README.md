# EXPERIMENTAL Jaguar LLAPI — rejected candidate

This binary compiled successfully, but it did not pass all candidate acceptance checks. It is retained for explicit experimental review and hardware testing only. It is not a timing-approved or stable release.

A false gate result means acceptance was not established; the original receipts below distinguish measured timing violations from incomplete validation or tool errors. Physical controller validation remains pending. This retention step does not publish to Update All or automatically approve any distribution. The workflow retains its failed status and all stable acceptance gates remain unchanged.

The dedicated LLAPI build owns USER_IO, so JagLink is unavailable. It adds two digital LLAPI ports using driver 1.2 and the selected controller profile; the original menu and autofire behaviour are retained.

## Build identity and acceptance state

```json
{
  "source_commit": "243a28de9dd2d75f96528f3336bac78291ad2e0d",
  "run_id": "47082542982",
  "run_attempt": "1",
  "variant": "single",
  "revision": "Jaguar_LLAPI_Single",
  "driver_version": "1.2",
  "controller_profile": 3,
  "compile_success": true,
  "five_category_timing_passed": false,
  "physical_cdc_passed": false,
  "cdc_returncode": 1,
  "candidate_accepted": false,
  "hardware_validation": "pending",
  "publication": "not_performed",
  "error": null,
  "compiled_rbf": {
    "name": "Jaguar_LLAPI_Single.rbf",
    "bytes": 4423500,
    "sha256": "b37c31c76856f17f3875fad2829f04d2a85b2fb414977eeef57b95e3737aa337"
  }
}
```

## Original timing and CDC receipts

```json
{
  "timing": {
    "accepted": false,
    "report": "/jaguar/llapi-reports/single/Jaguar_LLAPI_Single.sta.rpt",
    "required_categories": [
      "hold",
      "minimum pulse width",
      "recovery",
      "removal",
      "setup"
    ],
    "report_sha256": "133f5381d824d65c9d172513905411f6ed41c874fea0691c9d1b375c5549a1cb",
    "all_reported_rows": [
      [
        "setup",
        -11.687
      ],
      [
        "hold",
        0.24
      ],
      [
        "recovery",
        2.007
      ],
      [
        "removal",
        0.73
      ],
      [
        "minimum pulse width",
        0.427
      ]
    ],
    "worst_slack_ns": {
      "hold": 0.24,
      "minimum pulse width": 0.427,
      "recovery": 2.007,
      "removal": 0.73,
      "setup": -11.687
    }
  },
  "physical_cdc": {
    "schema_version": 1,
    "accepted": false,
    "total_data_paths": 0,
    "bound_ns": 8.0,
    "max_data_path_delay_ns": null,
    "failure": "Jaguar LLAPI CDC gate: no explicit clock-uncertainty point for 0/request->request_meta",
    "revision": "Jaguar_LLAPI_Single",
    "quartus_version": "Version 20.1.1 Build 720 11/11/2020 SJ Lite Edition",
    "ports": [
      {
        "port": 0,
        "expected_data_paths": 25,
        "detected_data_paths": 0
      },
      {
        "port": 1,
        "expected_data_paths": 25,
        "detected_data_paths": 0
      }
    ],
    "actual_clock_periods": {
      "0/source": {
        "name": "FPGA_CLK2_50",
        "period_ns": 20.0
      },
      "0/destination": {
        "name": "emu|pll|pll_inst|altera_pll_i|general[0].gpll~PLL_OUTPUT_COUNTER|divclk",
        "period_ns": 9.401
      }
    },
    "source_contract_sha256": {
      "jaguar_llapi_decode.sv": "2d47182481e2325497627a61a852476248c39886a1c1bf9b5d0dc9d63bbea84c",
      "jaguar_llapi_port_snapshot.sv": "bc87e42cc09b935944c060220938197a37800319c5d11cb9bdee40459f15aa3d",
      "jaguar_llapi_snapshot_cdc.sv": "1f0ebbc82232901833fbb61f9e7b1adb4c72914774997031aeba8062f37f89d4",
      "jaguar_llapi_input_compose.sv": "a7b052e112438bea3af688fcd415a772cebd613e616196b76c365004bca2add5",
      "jaguar_llapi_bridge.sv": "b670004f482a71e66ea8ef2850c3464750f3cfe26982b27853e3bba78c3736e6"
    },
    "constant_upper_bits": {
      "range": "joystick31:24",
      "value": 0,
      "required_physical_register_count": 0,
      "basis": "Exact tested RTL hashes; snapshot packs buttons0..20 and ownership21..23; absent upper holding/destination FFs checked"
    },
    "synchronizer_coverage": {
      "expected_chains": 4,
      "first_stage_registers": 4,
      "second_stage_registers": 4,
      "checked_setup_hold_paths": 0,
      "expected_checks_per_corner": 116
    },
    "net_delay_coverage": {
      "expected_constraint_pairs": 54,
      "expected_data_pairs": 50,
      "expected_token_pairs": 4,
      "verified_report_endpoint_pairs": 0,
      "report_scope": "Endpoint coverage; full path delay gate is independent of net-only report and net-only exception semantics"
    },
    "operating_conditions": [],
    "data_path_measurements": [],
    "token_path_measurements": [],
    "raw_reports": [
      "/jaguar/llapi-reports/single/cdc/mapped_register_inventory.txt",
      "/jaguar/llapi-reports/single/cdc/clocks.rpt",
      "/jaguar/llapi-reports/single/cdc/core_setup_top50.rpt",
      "/jaguar/llapi-reports/single/cdc/corner0_token_physical_paths.rpt",
      "/jaguar/llapi-reports/single/cdc/failure.txt"
    ],
    "limitations": [
      "This gate covers internal mailbox CDC, not complete-core STA sign-off.",
      "Physical USER_IO electrical behavior, external setup/hold and installed BlissSTer firmware/key mapping require hardware validation.",
      "Metastability is probabilistic; the generated MTBF report uses Quartus assumptions, not a measured adapter toggle rate.",
      "The Tcl API and fit hierarchy must be validated by this real Quartus20.1 execution; local mocks are not physical evidence."
    ]
  }
}
```

The accompanying BUILD.json contains the finalized source and report hashes. Original reports are retained alongside this experimental directory.

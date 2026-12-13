# SPDX-License-Identifier: GPL-2.0-or-later
# Run after a successful fit, from the project directory:
#   quartus_sta -t llapi/report_cdc.tcl <revision> <outputdir>
# Fail-closed physical mailbox gate. No asynchronous-path slack is used as proof.
# The 8 ns bound is checked on COMPLETE routed paths, not just constrained nets.
# Every available device operating condition is queried independently.
#
# Primary API references (Quartus 20.1, except get_timing_paths also verified18.1):
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_get_path.htm
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_get_path_info.htm
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_report_path.htm
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_report_net_delay.htm
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_get_register_info.htm
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_get_available_operating_conditions.htm
# https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_set_operating_conditions.htm
# https://resources.altera.com/quartushelp/18.1/tafs/tafs/tcl_pkg_sta_ver_1.0_cmd_get_timing_paths.htm
# Standard register optimization assignments:
# https://docs.altera.com/r/docs/683230/18.1/intel-quartus-prime-standard-edition-user-guide/register-to-register-timing-optimization-techniques
# https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/quartus-prime/90012/1/mnl_qsf_reference-683084-666591.pdf

namespace eval ::llapi_gate {
    variable root [file dirname [file dirname [file normalize [info script]]]]
    variable result [dict create schema_version 1 accepted false total_data_paths 0 \
        bound_ns 8.0 max_data_path_delay_ns null failure "not completed"]
    variable reports {}
    variable clocks [dict create]
    variable data_records {}
    variable token_records {}
    variable request_clock_allowances [dict create]
    variable corner_records {}
    variable data_seen [dict create]
    variable max_delay 0.0
    variable stage_checks 0
    variable net_pairs_checked 0
    variable source_contract [dict create]
    variable open_files {}
    variable source_hashes [dict create \
        jaguar_llapi_decode.sv 2d47182481e2325497627a61a852476248c39886a1c1bf9b5d0dc9d63bbea84c \
        jaguar_llapi_port_snapshot.sv bc87e42cc09b935944c060220938197a37800319c5d11cb9bdee40459f15aa3d \
        jaguar_llapi_snapshot_cdc.sv 1f0ebbc82232901833fbb61f9e7b1adb4c72914774997031aeba8062f37f89d4 \
        jaguar_llapi_input_compose.sv a7b052e112438bea3af688fcd415a772cebd613e616196b76c365004bca2add5 \
        jaguar_llapi_bridge.sv b670004f482a71e66ea8ef2850c3464750f3cfe26982b27853e3bba78c3736e6]

    proc fail {message} { error "Jaguar LLAPI CDC gate: $message" }
    proc number {value label} {
        if {![string is double -strict $value]} { fail "$label is not numeric: $value" }
        if {[catch {expr {double($value)}} n] || [regexp -nocase {nan|inf} $n]} {
            fail "$label is non-finite: $value"
        }
        if {abs($n) > 1.0e9} { fail "$label is outside a sensible nanosecond range: $value" }
        return $n
    }
    proc count {collection} {
        set n 0
        foreach_in_collection item $collection { incr n }
        return $n
    }
    proc require_one {n label} {
        if {$n != 1} { fail "$label does not resolve to exactly one object (found $n)" }
    }
    # Keep collections alive and consume opaque Quartus iterators in their loop.
    # Avoid returning an iterator from a helper like "only": the observed
    # 20.1.1 failure occurred after that pattern ("internal object ... not path").
    # The real-tool fixture must verify the fix; Tcl doubles cannot establish
    # Quartus object lifetimes. Return only ordinary names and numeric values.
    proc register_delay {port leaf option} {
        set registers [::jaguar_llapi_cdc::reg $port $leaf]
        set n 0
        foreach_in_collection object $registers {
            incr n
            set value [number [get_register_info $object $option] "$port/$leaf $option"]
        }
        require_one $n "$port/$leaf register microdelay"
        return $value
    }

    # Small JSON encoder; no optional Tcl JSON package is required in Quartus.
    proc js {value} {
        return "\"[string map [list \\ \\\\ \" \\\" \n \\n \r \\r \t \\t] $value]\""
    }
    proc ja {encoded_values} { return "\[[join $encoded_values ,]\]" }
    proc jo {encoded_dict} {
        set fields {}
        dict for {key value} $encoded_dict { lappend fields "[js $key]:$value" }
        return "\{[join $fields ,]\}"
    }
    proc record_json {record numeric_keys} {
        set encoded [dict create]
        dict for {key value} $record {
            if {[lsearch -exact $numeric_keys $key] >= 0} {
                dict set encoded $key $value
            } else { dict set encoded $key [js $value] }
        }
        return [jo $encoded]
    }
    proc report_pathname {name} {
        variable outputdir
        variable reports
        set path [file join $outputdir $name]
        if {[lsearch -exact $reports $path] < 0} { lappend reports $path }
        return $path
    }
    proc write_text {path content} {
        set fd [open $path w]
        puts $fd $content
        close $fd
    }
    proc bind_source_contract {} {
        variable root
        variable source_hashes
        variable source_contract
        dict for {file expected} $source_hashes {
            set path [file join $root llapi rtl $file]
            set digest [lindex [exec sha256sum -- $path] 0]
            if {$digest ne $expected} { fail "source-contract hash mismatch for $file: $digest" }
            dict set source_contract $file $digest
        }
    }
    proc role {leaf} {
        if {[string match {holding*} $leaf] || $leaf in {request ack_meta ack_sync}} { return source }
        return destination
    }
    proc clock_for {path side port leaf} {
        variable clocks
        set clk [get_path_info $path -${side}_clock]
        if {$clk eq ""} { fail "missing $side clock for port$port/$leaf" }
        if {[get_path_info $path -${side}_clock_is_inverted] != 0} {
            fail "unexpected inverted clock for port$port/$leaf"
        }
        set name [get_clock_info $clk -name]
        set period [number [get_clock_info $clk -period] "$name period"]
        set domain [role $leaf]
        if {$domain eq "source"} {
            if {$name ne "FPGA_CLK2_50" || abs($period-20.0) > 0.01} {
                fail "source must be FPGA_CLK2_50 at20ns; found $name at $period"
            }
        } else {
            # Original pll_0002.v is106.363636/53.181818MHz. These narrow
            # windows tolerate report rounding, not an unreviewed faster PLL.
            if {!(($period >= 9.39 && $period <= 9.42) || ($period >= 18.79 && $period <= 18.82))} {
                fail "unreviewed destination period $period for $name"
            }
        }
        set key "$port/$domain"
        set value [dict create name $name period_ns $period]
        if {[dict exists $clocks $key] && [dict get $clocks $key] ne $value} {
            fail "multiple inconsistent clocks for $key"
        }
        dict set clocks $key $value
        return [list $name $period]
    }
    proc endpoints {path port source target} {
        foreach side {from to} leaf [list $source $target] {
            set node [get_path_info $path -$side]
            if {$node eq "" || [get_node_info $node -name] ne [::jaguar_llapi_cdc::name $port $leaf]} {
                fail "unexpected physical/timing endpoint $side on $port/$source->$target"
            }
        }
    }
    proc false_path_details {port source target corner} {
        set from [::jaguar_llapi_cdc::reg $port $source]
        set to [::jaguar_llapi_cdc::reg $port $target]
        set paths [get_timing_paths -false_path -setup -npaths 1 -detail full_path -from $from -to $to]
        set n 0
        foreach_in_collection path $paths {
            incr n
            endpoints $path $port $source $target
            lassign [clock_for $path from $port $source] source_clock source_period
            lassign [clock_for $path to $port $target] target_clock target_period
            if {$source_clock eq $target_clock} { fail "mailbox crossing unexpectedly has a single clock" }
            set skew [number [get_path_info $path -clock_skew] clock_skew]
            set uncertainty 0.0
            set uncertainty_points 0
            set points [get_path_info $path -required_points]
            foreach_in_collection point $points {
                if {[get_point_info $point -type] eq "unc"} {
                    set uncertainty [expr {$uncertainty + abs([number [get_point_info $point -incremental_delay] uncertainty])}]
                    incr uncertainty_points
                }
            }
            if {$uncertainty_points == 0} { fail "no explicit clock-uncertainty point for $port/$source->$target" }
        }
        require_one $n "cut-path clock detail $port/$source->$target"
        report_timing -false_path -setup -npaths 1 -detail full_path -from $from -to $to \
            -file [report_pathname "corner${corner}_cut_clock_paths.rpt"] -append
        set tco [register_delay $port $source -tco]
        set tsu [register_delay $port $target -tsu]
        return [dict create source_period_ns $source_period destination_period_ns $target_period \
            clock_skew_ns $skew uncertainty_ns $uncertainty source_tco_ns $tco destination_tsu_ns $tsu]
    }
    proc measure_crossing {pair corner category} {
        variable max_delay
        variable data_seen
        variable data_records
        variable token_records
        variable request_clock_allowances
        lassign $pair port source target
        set from [::jaguar_llapi_cdc::reg $port $source]
        set to [::jaguar_llapi_cdc::reg $port $target]
        set paths [get_path -npaths 1 -from $from -to $to]
        set n 0
        foreach_in_collection path $paths {
            incr n
            endpoints $path $port $source $target
            set arrival [number [get_path_info $path -arrival_time] physical_arrival_time]
            set data_delay [number [get_path_info $path -data_delay] physical_data_delay]
        }
        require_one $n "physical path $port/$source->$target"
        set rendered [report_path -npaths 1 -show_routing -from $from -to $to \
            -file [report_pathname "corner${corner}_${category}_physical_paths.rpt"] -append]
        if {[llength $rendered] != 2 || [lindex $rendered 0] != 1} {
            fail "report_path did not return one measured path for $port/$source->$target: $rendered"
        }
        set reported [number [lindex $rendered 1] report_path_longest_delay]
        set measured [expr {max($arrival,$data_delay,$reported)}]
        if {$arrival < 0 || $data_delay < 0 || $reported < 0 || $measured > 8.0} {
            fail "complete physical $category path $port/$source->$target exceeds8ns: $measured"
        }
        set details [false_path_details $port $source $target $corner]
        # Taking max(arrival,data_delay,report_path) is conservative where the
        # APIs expose different endpoint conventions. Tco/Tsu are additionally
        # reserved (possibly double-counted), never assumed to be zero. Actual
        # reported clock skew/uncertainty and a further1ns guard are reserved.
        # The earliest protocol capture is two destination periods after the
        # first possible request sample. Same-domain control paths are checked
        # separately below. Cut-path slack itself is deliberately never read.
        set cost [expr {$measured + abs([dict get $details source_tco_ns]) + \
            abs([dict get $details destination_tsu_ns]) + abs([dict get $details clock_skew_ns]) + \
            [dict get $details uncertainty_ns] + 1.0}]
        if {$category eq "data"} {
            # The two-edge window starts at request_meta's first sample, not at
            # the holding FF. Both clock-path offsets therefore matter. Bound
            # their difference by the SUM of absolute measured skews; reserve
            # both reported uncertainties and endpoint microdelays as well.
            set key "$corner/$port"
            if {![dict exists $request_clock_allowances $key]} {
                fail "missing request-token clock allowance for $key"
            }
            set request_details [dict get $request_clock_allowances $key]
            foreach field {clock_skew_ns uncertainty_ns source_tco_ns destination_tsu_ns} {
                set value [dict get $request_details $field]
                dict set details request_token_$field $value
                set cost [expr {$cost + abs($value)}]
            }
        } elseif {$source eq "request"} {
            dict set request_clock_allowances "$corner/$port" $details
        }
        set margin [expr {2.0*[dict get $details destination_period_ns] - $cost}]
        if {$margin <= 0.0} { fail "no conservative two-cycle capture margin for $port/$source->$target: $margin" }
        set record [dict merge [dict create port $port source $source destination $target corner $corner \
            data_path_delay_ns $measured arrival_time_ns $arrival data_delay_ns $data_delay \
            report_path_delay_ns $reported conservative_capture_margin_ns $margin] $details]
        if {$category eq "data"} {
            set max_delay [expr {max($max_delay,$measured)}]
            dict set data_seen "$port/$source/$target" 1
            lappend data_records $record
        } else { lappend token_records $record }
    }
    proc check_stage {pair corner} {
        variable stage_checks
        lassign $pair port source target
        set from [::jaguar_llapi_cdc::reg $port $source]
        set to [::jaguar_llapi_cdc::reg $port $target]
        foreach analysis {setup hold} {
            set paths [get_timing_paths -$analysis -npaths 1 -detail full_path -from $from -to $to]
            set n 0
            foreach_in_collection path $paths {
                incr n
                endpoints $path $port $source $target
                lassign [clock_for $path from $port $source] c1 p1
                lassign [clock_for $path to $port $target] c2 p2
                if {$c1 ne $c2} { fail "synchronizer/control stage unexpectedly crosses clocks" }
                set slack [number [get_path_info $path -slack] "same-domain $analysis slack"]
                if {$slack < 0.0} { fail "$analysis violation on control stage $port/$source->$target: $slack" }
            }
            require_one $n "$analysis control stage $port/$source->$target"
            report_timing -$analysis -npaths 1 -detail full_path -from $from -to $to \
                -file [report_pathname "corner${corner}_control_${analysis}.rpt"] -append
            incr stage_checks
        }
    }
    proc net_report {corner} {
        variable net_pairs_checked
        set path [report_pathname "corner${corner}_net_delay.rpt"]
        # In 20.1, omitting -nworst reports every result for each set_net_delay
        # analysis. Do not truncate endpoint coverage to an arbitrary row count.
        report_net_delay -file $path
        set fd [open $path r]
        set content [read $fd]
        close $fd
        if {[string length [string trim $content]] == 0} { fail "empty net-delay report" }
        foreach pair [concat $::jaguar_llapi_cdc::data_pairs $::jaguar_llapi_cdc::token_pairs] {
            lassign $pair port source target
            foreach leaf [list $source $target] {
                set fullname [::jaguar_llapi_cdc::name $port $leaf]
                if {[string first $fullname $content] < 0} {
                    fail "net-delay report does not identify expected endpoint: $fullname"
                }
            }
            incr net_pairs_checked
        }
    }
    proc run {} {
        variable result
        variable revision
        variable outputdir
        variable root
        variable corner_records
        variable clocks
        variable data_seen
        variable max_delay
        variable stage_checks
        variable net_pairs_checked
        bind_source_contract
        package require ::quartus::project
        package require ::quartus::sta
        project_open $revision -revision $revision
        create_timing_netlist
        # Preserve an inventory even when an SDC collection mismatch fails.
        set inventory {}
        foreach_in_collection r [get_registers {*llapi_bridge*}] { lappend inventory [get_register_info $r -name] }
        write_text [report_pathname mapped_register_inventory.txt] [join $inventory \n]
        read_sdc
        if {![namespace exists ::jaguar_llapi_cdc] || ![info exists ::jaguar_llapi_cdc::constraint_count] || \
            $::jaguar_llapi_cdc::constraint_count != 54} {
            fail "dedicated mailbox constraints were not loaded and applied exactly 54 times"
        }
        update_timing_netlist
        report_clocks -file [report_pathname clocks.rpt]
        # Diagnostic evidence for the original core, at the current corner.
        # This neither changes constraints nor substitutes for either gate.
        report_timing -setup -npaths 50 -nworst 1 -detail full_path \
            -file [report_pathname core_setup_top50.rpt]
        set conditions [get_available_operating_conditions -all]
        if {[count $conditions] < 1} { fail "no available operating conditions" }
        set corner 0
        foreach_in_collection condition $conditions {
            set_operating_conditions $condition
            update_timing_netlist
            set corner_data_before [llength $::llapi_gate::data_records]
            set corner_tokens_before [llength $::llapi_gate::token_records]
            foreach pair $::jaguar_llapi_cdc::token_pairs { measure_crossing $pair $corner token }
            foreach pair $::jaguar_llapi_cdc::data_pairs { measure_crossing $pair $corner data }
            foreach pair $::jaguar_llapi_cdc::stage_pairs { check_stage $pair $corner }
            net_report $corner
            report_metastability -nchains 10000 -file [report_pathname "corner${corner}_metastability.rpt"]
            if {[llength $::llapi_gate::data_records] - $corner_data_before != 50 || \
                [llength $::llapi_gate::token_records] - $corner_tokens_before != 4} { fail "incomplete corner coverage" }
            set condition_name [get_operating_conditions_info $condition -display_name]
            if {$condition_name eq ""} { fail "missing readable operating-condition name" }
            set condition_id [get_operating_conditions_info $condition -name]
            if {$condition_id eq ""} { fail "missing stable operating-condition name" }
            lappend corner_records [dict create index $corner condition $condition_id condition_name $condition_name \
                model [get_operating_conditions_info $condition -model] \
                temperature_c [number [get_operating_conditions_info $condition -temperature] temperature] \
                voltage_mv [number [get_operating_conditions_info $condition -voltage] voltage] \
                data_paths 50 token_paths 4 control_setup_hold_checks 116 net_constraint_pairs 54]
            incr corner
        }
        if {[dict size $data_seen] != 50 || [dict size $clocks] != 4 || \
            [llength $::llapi_gate::token_records] != 4*$corner || \
            $stage_checks != 116*$corner || $net_pairs_checked != 54*$corner} {
            fail "final path, clock, synchronizer or net-report coverage is incomplete"
        }
        foreach domain {source destination} {
            if {[dict get $clocks "0/$domain"] ne [dict get $clocks "1/$domain"]} {
                fail "ports disagree about the $domain clock"
            }
        }
        dict set result accepted true
        dict set result total_data_paths 50
        dict set result max_data_path_delay_ns $max_delay
        dict set result failure ""
    }
    proc save {} {
        variable outputdir
        variable revision
        variable result
        variable reports
        variable clocks
        variable source_contract
        variable data_records
        variable token_records
        variable corner_records
        variable data_seen
        variable stage_checks
        variable net_pairs_checked
        variable max_delay
        dict set result total_data_paths [dict size $data_seen]
        if {[dict size $data_seen] > 0} { dict set result max_data_path_delay_ns $max_delay }
        set json [dict create]
        dict for {key value} $result {
            if {$key eq "failure"} { dict set json $key [js $value] } else { dict set json $key $value }
        }
        dict set json revision [js $revision]
        if {[info exists ::quartus(version)]} { dict set json quartus_version [js $::quartus(version)] }
        set perport {}
        foreach port {0 1} {
            set detected 0
            dict for {key ignored} $data_seen { if {[string match "$port/*" $key]} { incr detected } }
            lappend perport [jo [dict create port $port expected_data_paths 25 detected_data_paths $detected]]
        }
        dict set json ports [ja $perport]
        set encoded_clocks [dict create]
        dict for {key value} $clocks { dict set encoded_clocks $key [record_json $value {period_ns}] }
        dict set json actual_clock_periods [jo $encoded_clocks]
        set contract [dict create]
        dict for {key value} $source_contract { dict set contract $key [js $value] }
        dict set json source_contract_sha256 [jo $contract]
        dict set json constant_upper_bits [jo [dict create range [js "joystick31:24"] value 0 \
            required_physical_register_count 0 basis [js "Exact tested RTL hashes; snapshot packs buttons0..20 and ownership21..23; absent upper holding/destination FFs checked"]]]
        set first_stage_registers 0
        set second_stage_registers 0
        if {[info exists ::jaguar_llapi_cdc::regs]} {
            foreach port {0 1} {
                foreach leaf {ack_meta request_meta} {
                    if {[dict exists $::jaguar_llapi_cdc::regs "$port/$leaf"]} { incr first_stage_registers }
                }
                foreach leaf {ack_sync request_sync} {
                    if {[dict exists $::jaguar_llapi_cdc::regs "$port/$leaf"]} { incr second_stage_registers }
                }
            }
        }
        dict set json synchronizer_coverage [jo [dict create expected_chains 4 \
            first_stage_registers $first_stage_registers second_stage_registers $second_stage_registers \
            checked_setup_hold_paths $stage_checks \
            expected_checks_per_corner 116]]
        dict set json net_delay_coverage [jo [dict create expected_constraint_pairs 54 \
            expected_data_pairs 50 expected_token_pairs 4 verified_report_endpoint_pairs $net_pairs_checked \
            report_scope [js "Endpoint coverage; full path delay gate is independent of net-only report and net-only exception semantics"]]]
        set encoded {}
        foreach item $corner_records { lappend encoded [record_json $item {index temperature_c voltage_mv data_paths token_paths control_setup_hold_checks net_constraint_pairs}] }
        dict set json operating_conditions [ja $encoded]
        set numeric {port corner data_path_delay_ns arrival_time_ns data_delay_ns report_path_delay_ns \
            conservative_capture_margin_ns source_period_ns destination_period_ns clock_skew_ns uncertainty_ns \
            source_tco_ns destination_tsu_ns request_token_clock_skew_ns request_token_uncertainty_ns \
            request_token_source_tco_ns request_token_destination_tsu_ns}
        set encoded {}
        foreach item $data_records { lappend encoded [record_json $item $numeric] }
        dict set json data_path_measurements [ja $encoded]
        set encoded {}
        foreach item $token_records { lappend encoded [record_json $item $numeric] }
        dict set json token_path_measurements [ja $encoded]
        set encoded {}
        foreach item $reports { lappend encoded [js $item] }
        dict set json raw_reports [ja $encoded]
        dict set json limitations [ja [list \
            [js "This gate covers internal mailbox CDC, not complete-core STA sign-off."] \
            [js "Physical USER_IO electrical behavior, external setup/hold and installed BlissSTer firmware/key mapping require hardware validation."] \
            [js "Metastability is probabilistic; the generated MTBF report uses Quartus assumptions, not a measured adapter toggle rate."] \
            [js "The Tcl API and fit hierarchy must be validated by this real Quartus20.1 execution; local mocks are not physical evidence."]]]
        write_text [file join $outputdir CDC.json] [jo $json]
    }
}

# quartus(args) is the documented executable -t interface. argv is only a
# fallback for standalone Tcl failure-path testing without Quartus installed.
# https://docs.altera.com/r/docs/683325/18.1/quartus-prime-standard-edition-user-guide-scripting/accessing-command-line-arguments
set script_args {}
if {[info exists ::quartus(args)]} {
    set script_args $::quartus(args)
} elseif {[info exists ::argv]} {
    set script_args $::argv
}
set ::llapi_gate::revision [lindex $script_args 0]
if {[llength $script_args] >= 2} {
    set ::llapi_gate::outputdir [file normalize [lindex $script_args 1]]
} else {
    set ::llapi_gate::outputdir [file normalize llapi_cdc_failure]
}
file mkdir $::llapi_gate::outputdir
set status [catch {
    if {[llength $script_args] != 2} {
        error "Usage: quartus_sta -t llapi/report_cdc.tcl <revision> <outputdir>"
    }
    ::llapi_gate::run
} problem options]
if {$status} {
    dict set ::llapi_gate::result accepted false
    dict set ::llapi_gate::result failure $problem
    if {[dict exists $options -errorinfo]} {
        ::llapi_gate::write_text [::llapi_gate::report_pathname failure.txt] [dict get $options -errorinfo]
    }
}
::llapi_gate::save
if {$status} {
    puts stderr $problem
    exit 1
}
puts "Jaguar LLAPI physical CDC gate accepted 50 data paths at every available operating condition."
exit 0

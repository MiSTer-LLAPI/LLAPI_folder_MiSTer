# SPDX-License-Identifier: GPL-2.0-or-later
# Regression for the opaque-object failure seen in the real Quartus 20.1.1 job.
# Run: tclsh llapi/tests/test_cdc_api.tcl
# This strict API double expires iterator handles at the end of their loop.
# It is a script regression, NOT routed timing/CDC evidence. The separate
# run_cdc_smoke.py fixture must exercise the unchanged gate in real Quartus.

set root [file dirname [file dirname [file dirname [file normalize [info script]]]]]
set fd [open [file join $root llapi report_cdc.tcl] r]
set source [read $fd]
close $fd
# Load the real procedures, without executing the command-line gate. Do not
# add a production bypass flag just to let this focused regression source it.
set boundary [string first "\n# quartus(args)" $source]
if {$boundary < 0} { error "cannot find the CDC command-line entry boundary" }
eval [string range $source 0 [expr {$boundary - 1}]]

namespace eval ::api_double {
    variable serial 0
    variable collections [dict create]
    variable objects [dict create]
    variable faults [dict create]
    proc option {args name} {
        set at [lsearch -exact $args $name]
        if {$at < 0 || $at + 1 >= [llength $args]} { error "missing API option $name" }
        return [lindex $args [expr {$at + 1}]]
    }
    proc setting {key default} {
        variable faults
        if {[dict exists $faults $key]} { return [dict get $faults $key] }
        return $default
    }
    proc collection {kind records} {
        variable serial
        variable collections
        set id collection[incr serial]
        dict set collections $id [list $kind $records]
        return $id
    }
    proc object_data {id kind} {
        variable objects
        if {![dict exists $objects $id] || [lindex [dict get $objects $id] 0] ne $kind} {
            error "expired or wrong opaque $kind object"
        }
        return [lindex [dict get $objects $id] 1]
    }
    proc register_data {collection} {
        variable collections
        lassign [dict get $collections $collection] kind records
        if {$kind ne "register" || [llength $records] != 1} { error "invalid register collection" }
        return [lindex $records 0]
    }
    proc path_collection {mode args} {
        set from [register_data [option $args -from]]
        set to [register_data [option $args -to]]
        set record [dict create from $from to $to mode $mode]
        set records {}
        for {set n 0} {$n < [setting ${mode}_count 1]} {incr n} { lappend records $record }
        return [collection path $records]
    }
    proc clock_id {register} {
        lassign $register port leaf
        if {[string match {holding*} $leaf] || $leaf in {request ack_meta ack_sync}} {
            return opaque_source_clock
        }
        return opaque_destination_clock
    }
    proc report {args} {
        set fd [open [option $args -file] a]
        puts $fd "Synthetic Tcl API regression only; not a Quartus report."
        close $fd
    }
}

proc foreach_in_collection {variable collection body} {
    upvar 1 $variable item
    lassign [dict get $::api_double::collections $collection] kind records
    foreach record $records {
        set id opaque[incr ::api_double::serial]
        dict set ::api_double::objects $id [list $kind $record]
        set item $id
        set code [catch {uplevel 1 $body} result options]
        dict unset ::api_double::objects $id
        if {$code} { return -options $options $result }
    }
}
namespace eval ::jaguar_llapi_cdc {
    proc name {port leaf} { return [format {bridge|port[%d].transfer|%s} $port $leaf] }
    proc reg {port leaf} {
        set records {}
        for {set n 0} {$n < [::api_double::setting register_count 1]} {incr n} {
            lappend records [list $port $leaf]
        }
        return [::api_double::collection register $records]
    }
}
proc get_path {args} { return [::api_double::path_collection physical {*}$args] }
proc get_timing_paths {args} {
    set mode [expr {[lsearch -exact $args -false_path] >= 0 ? "cut" :
        [lsearch -exact $args -hold] >= 0 ? "hold" : "setup"}]
    return [::api_double::path_collection $mode {*}$args]
}
proc get_path_info {id option} {
    set path [::api_double::object_data $id path]
    switch -- $option {
        -from { return [dict get $path from] }
        -to {
            set target [dict get $path to]
            if {[::api_double::setting wrong_endpoint 0]} { lset target 1 unexpected_register }
            return $target
        }
        -arrival_time { return [::api_double::setting arrival 2.0] }
        -data_delay { return [::api_double::setting delay 1.8] }
        -from_clock { return [::api_double::clock_id [dict get $path from]] }
        -to_clock { return [::api_double::clock_id [dict get $path to]] }
        -from_clock_is_inverted - -to_clock_is_inverted { return 0 }
        -clock_skew { return 0.1 }
        -slack { return [::api_double::setting [dict get $path mode]_slack 0.25] }
        -required_points {
            set points [list [list unc [::api_double::setting uncertainty -0.1]]]
            if {[::api_double::setting missing_uncertainty 0]} { set points {} }
            return [::api_double::collection point $points]
        }
        default { error "unexpected get_path_info option $option" }
    }
}
proc get_node_info {node option} {
    if {$option ne "-name"} { error "unexpected get_node_info option $option" }
    return [::jaguar_llapi_cdc::name {*}$node]
}
proc get_clock_info {clock option} {
    switch -- $clock {
        opaque_source_clock {
            set name FPGA_CLK2_50
            set period [::api_double::setting source_period 20.0]
        }
        opaque_destination_clock {
            set name fixture_clk_sys
            set period [::api_double::setting destination_period 9.401]
        }
        default { error "unexpected clock object" }
    }
    switch -- $option {
        -name { return $name }
        -period { return $period }
        default { error "unexpected get_clock_info option $option" }
    }
}
proc get_point_info {id option} {
    lassign [::api_double::object_data $id point] type delay
    switch -- $option {
        -type { return $type }
        -incremental_delay { return $delay }
        default { error "unexpected get_point_info option $option" }
    }
}
proc get_register_info {id option} {
    ::api_double::object_data $id register
    switch -- $option {
        -tco { return 0.2 }
        -tsu { return 0.15 }
        default { error "unexpected get_register_info option $option" }
    }
}
proc report_path {args} {
    ::api_double::report {*}$args
    return [list [::api_double::setting report_count 1] [::api_double::setting report_delay 1.9]]
}
proc report_timing {args} { ::api_double::report {*}$args }

proc assert {condition message} {
    if {![uplevel 1 [list expr $condition]]} { error $message }
}
proc reset_gate {{faults {}}} {
    set ::api_double::faults $faults
    set ::api_double::objects [dict create]
    set ::api_double::collections [dict create]
    foreach variable {clocks data_seen request_clock_allowances} {
        set ::llapi_gate::$variable [dict create]
    }
    foreach variable {data_records token_records reports} { set ::llapi_gate::$variable {} }
    set ::llapi_gate::max_delay 0.0
    set ::llapi_gate::stage_checks 0
}
set tests 0
proc rejects {label faults script pattern} {
    reset_gate $faults
    set code [catch {uplevel 1 $script} message]
    assert {$code == 1} "$label did not fail closed"
    assert {[string match $pattern $message]} "$label failed for the wrong reason: $message"
    incr ::tests
}

set directory [file join /tmp jaguar-cdc-api-[pid]-[clock clicks]]
file mkdir $directory
set ::llapi_gate::outputdir $directory
set status [catch {
    reset_gate
    # Show that the double actually exposes the escaped-handle failure class.
    set collection [get_path -npaths 1 -from [::jaguar_llapi_cdc::reg 0 request] \
        -to [::jaguar_llapi_cdc::reg 0 request_meta]]
    foreach_in_collection path $collection { set escaped $path }
    set code [catch {get_path_info $escaped -arrival_time} message]
    assert {$code == 1 && [string match {expired*} $message]} "opaque handles did not expire"
    incr tests

    foreach port {0 1} {
        foreach pair {{request request_meta} {acknowledge ack_meta}} {
            ::llapi_gate::measure_crossing [linsert $pair 0 $port] 0 token
        }
        foreach pair {{{holding[0]} {dst_joystick[0]}} {{holding[32]} dst_valid}} {
            ::llapi_gate::measure_crossing [linsert $pair 0 $port] 0 data
        }
        foreach pair {{request_meta request_sync} {ack_meta ack_sync}} {
            ::llapi_gate::check_stage [linsert $pair 0 $port] 0
        }
    }
    assert {[llength $::llapi_gate::token_records] == 4} "token measurements missing"
    assert {[llength $::llapi_gate::data_records] == 4} "data measurements missing"
    assert {$::llapi_gate::stage_checks == 8} "setup/hold stages missing"
    assert {$::llapi_gate::max_delay == 2.0} "physical delay changed"
    assert {[dict get $::llapi_gate::clocks 0/source name] eq "FPGA_CLK2_50"} "clock name missing"
    incr tests

    reset_gate {arrival 8.0 delay 8.0 report_delay 8.0}
    ::llapi_gate::measure_crossing {0 request request_meta} 0 token
    assert {[dict get [lindex $::llapi_gate::token_records 0] data_path_delay_ns] == 8.0} "8ns bound changed"
    incr tests

    foreach fault {arrival delay report_delay} {
        rejects "$fault over bound" [dict create $fault 8.001] \
            {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*exceeds8ns*}
    }
    rejects negative {arrival -0.001} \
        {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*physical*path*}
    rejects nonfinite {delay NaN} \
        {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*non-finite*}
    foreach count {0 2} {
        foreach mode {physical cut} {
            rejects "$mode count $count" [dict create ${mode}_count $count] \
                {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*exactly one object*}
        }
        rejects "report count $count" [dict create report_count $count] \
            {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*one measured path*}
        rejects "register count $count" [dict create register_count $count] \
            {::llapi_gate::register_delay 0 request -tco} {*exactly one object*}
    }
    rejects endpoint {wrong_endpoint 1} \
        {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*unexpected physical/timing endpoint*}
    rejects uncertainty {missing_uncertainty 1} \
        {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*no explicit clock-uncertainty*}
    rejects clock {source_period 10.0} \
        {::llapi_gate::measure_crossing {0 request request_meta} 0 token} {*source must be FPGA_CLK2_50*}
    rejects ordering {} \
        {::llapi_gate::measure_crossing {0 {holding[0]} {dst_joystick[0]}} 0 data} {*missing request-token*}
    foreach analysis {setup hold} {
        rejects "$analysis violation" [dict create ${analysis}_slack -0.001] \
            {::llapi_gate::check_stage {0 request_meta request_sync} 0} {*violation on control stage*}
    }
    rejects missing_stage {hold_count 0} \
        {::llapi_gate::check_stage {0 request_meta request_sync} 0} {*exactly one object*}
} problem options]
file delete -force $directory
if {$status} {
    puts stderr [dict get $options -errorinfo]
    exit 1
}
puts "PASS: $tests CDC Tcl API regressions (synthetic objects; no physical acceptance)."
exit 0

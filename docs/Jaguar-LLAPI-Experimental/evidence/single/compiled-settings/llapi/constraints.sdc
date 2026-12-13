# SPDX-License-Identifier: GPL-2.0-or-later
# Read after the original Jaguar/platform SDC. Existing exclusive clock groups
# remain unchanged. set_net_delay is a physical net bound, independent of those
# groups; it is NOT a complete bundled-data proof. report_cdc.tcl measures every
# complete data path, including any inserted mux, after fitting at each corner.
# Quartus 20.1: https://resources.altera.com/quartushelp/20.1/tafs/tafs/tcl_pkg_sdc_ext_ver_1.0_cmd_set_net_delay.htm
namespace eval ::jaguar_llapi_cdc {
    variable bound_ns 8.0
    variable regs [dict create]
    variable inventory {}
    variable data_pairs {}
    variable token_pairs {}
    variable stage_pairs {}
    variable constraint_count 0

    proc fail {message} { error "Jaguar LLAPI CDC: $message" }

    # Exact-name re-selection without Tcl bus-bracket wildcard ambiguity. A '?'
    # is used for each literal bracket, then both count AND full name are checked.
    # We do not use -no_duplicates: a synthesized clone must fail this inventory.
    proc one_reg {name} {
        if {[regexp {[\\*?]} $name]} { fail "unsupported register-name escaping: $name" }
        set pattern [string map [list {[} ? {]} ?] $name]
        set selected [get_registers [list $pattern]]
        set seen {}
        foreach_in_collection object $selected { lappend seen [get_register_info $object -name] }
        if {[llength $seen] != 1 || [lindex $seen 0] ne $name} {
            fail "exact register selection failed for $name: $seen"
        }
        return $selected
    }

    proc reg {port leaf} {
        variable regs
        set key "$port/$leaf"
        if {![dict exists $regs $key]} { fail "missing required register $key" }
        return [one_reg [dict get $regs $key]]
    }

    proc name {port leaf} {
        variable regs
        set key "$port/$leaf"
        if {![dict exists $regs $key]} { fail "missing required register $key" }
        return [dict get $regs $key]
    }

    proc collect {} {
        variable regs
        variable inventory
        variable data_pairs
        variable token_pairs
        variable stage_pairs
        set regs [dict create]
        set inventory {}
        set data_pairs {}
        set token_pairs {}
        set stage_pairs {}
        foreach_in_collection object [get_registers {*llapi_bridge*}] {
            set fullname [get_register_info $object -name]
            lappend inventory $fullname
            # The generated instance is port[n].transfer; typed hierarchy names
            # may precede it. No broad fallback is accepted for an unknown fit.
            if {![regexp {(?:^|\|)(?:[^|:]+:)?port\[([01])\]\.transfer\|(.+)$} $fullname -> port leaf]} {
                if {[string first transfer $fullname] >= 0} {
                    fail "unrecognized mailbox hierarchy: $fullname"
                }
                continue
            }
            set key "$port/$leaf"
            if {[dict exists $regs $key]} { fail "duplicate mailbox register $key" }
            if {[regexp {^(holding|dst_joystick)\[([0-9]+)\]$} $leaf -> kind bit]} {
                if {$bit >= 24 && $bit <= 31} {
                    fail "unexpected retained constant payload register: $fullname"
                }
                if {$bit > 32 || ($kind eq "dst_joystick" && $bit > 23)} {
                    fail "unexpected payload index: $fullname"
                }
            } elseif {![regexp {^(request|acknowledge|ack_meta|ack_sync|request_meta|request_sync|dst_valid|dst_update|previous_valid|invalid_pending|data_pending|latest_joystick\[[0-9]+\])$} $leaf]} {
                fail "unrecognized or duplicated mailbox register: $fullname"
            }
            dict set regs $key $fullname
        }
        foreach port {0 1} {
            foreach leaf {request acknowledge ack_meta ack_sync request_meta request_sync dst_valid} {
                reg $port $leaf
            }
            # Buttons 0..20 and ownership 21..23 are one coherent payload.
            for {set bit 0} {$bit <= 23} {incr bit} {
                set source [format {holding[%d]} $bit]
                set target [format {dst_joystick[%d]} $bit]
                reg $port $source
                reg $port $target
                lappend data_pairs [list $port $source $target]
            }
            reg $port {holding[32]}
            lappend data_pairs [list $port {holding[32]} dst_valid]
            lappend token_pairs [list $port request request_meta]
            lappend token_pairs [list $port acknowledge ack_meta]
            lappend stage_pairs [list $port request_meta request_sync]
            lappend stage_pairs [list $port ack_meta ack_sync]
            # Protect the third destination edge that actually captures data,
            # and the return handshake's permission to overwrite holding.
            lappend stage_pairs [list $port request_sync acknowledge]
            lappend stage_pairs [list $port ack_sync request]
            for {set bit 0} {$bit <= 23} {incr bit} {
                lappend stage_pairs [list $port request_sync [format {dst_joystick[%d]} $bit]]
            }
            lappend stage_pairs [list $port request_sync dst_valid]
        }
        if {[llength $data_pairs] != 50 || [llength $token_pairs] != 4 || [llength $stage_pairs] != 58} {
            fail "internal coverage contract is inconsistent"
        }
    }

    proc apply_constraints {} {
        variable data_pairs
        variable token_pairs
        variable constraint_count
        variable bound_ns
        collect
        set constraint_count 0
        foreach pair [concat $data_pairs $token_pairs] {
            lassign $pair port source target
            set_net_delay -max $bound_ns -from [reg $port $source] -to [reg $port $target]
            incr constraint_count
        }
    }
}
::jaguar_llapi_cdc::apply_constraints

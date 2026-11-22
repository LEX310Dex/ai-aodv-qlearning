  # Define the simulator
set ns [new Simulator]

# Define topology parameters (Define these first!)
set val(nn) 500             ;# Number of nodes
set val(x) 100            ;# X dimension of topology
set val(y) 100            ;# Y dimension of topology		#ce qu'on faisait est changer le nombre de noeuds et dimension topo , et temps de simmulation (qui est crucial)
set val(stop) 1800           ;# Simulation time

# Define output files
set tracefile [open out.tr w]
#set namfile [open out.nam w]
$ns trace-all $tracefile
#$ns namtrace-all-wireless $namfile $val(x) $val(y) ;# Wireless NAM events

# Create the God object
create-god $val(nn)

# Create topography
set topo [new Topography]
$topo load_flatgrid $val(x) $val(y)

# Configure nodes
$ns node-config -adhocRouting AODV \
                -llType LL \
                -macType Mac/802_11 \
                -ifqType Queue/DropTail/PriQueue \
                -ifqLen 50 \
                -antType Antenna/OmniAntenna \
                -propType Propagation/TwoRayGround \
                -phyType Phy/WirelessPhy \
                -channelType Channel/WirelessChannel \
                -topoInstance $topo \
                -agentTrace ON \
                -routerTrace ON \
                -macTrace OFF

# Create nodes
for {set i 0} {$i < $val(nn)} {incr i} {
    set node_($i) [$ns node]
    $node_($i) random-motion 0
}

# Set random initial positions and mobility
for {set i 0} {$i < $val(nn)} {incr i} {
    $node_($i) set X_ [expr rand()*$val(x)]
    $node_($i) set Y_ [expr rand()*$val(y)]
    $node_($i) set Z_ 0.0
}

# Traffic pattern
for {set i 0} {$i < 10} {incr i} {
    set udp_($i) [new Agent/UDP]
    set null_($i) [new Agent/Null]
    $ns attach-agent $node_($i) $udp_($i)
    $ns attach-agent $node_([expr ($i+1) % $val(nn)]) $null_($i)
    set cbr_($i) [new Application/Traffic/CBR]
    $cbr_($i) attach-agent $udp_($i)
    $ns connect $udp_($i) $null_($i)
    $ns at 1.0 "$cbr_($i) start"
}

# Add movement (Random Waypoint Model)
for {set i 0} {$i < $val(nn)} {incr i} {
    $ns at [expr 10 * $i] "$node_($i) setdest [expr rand()*$val(x)] [expr rand()*$val(y)] [expr 10+rand()*20]"
}

# Define trace callback for packet send
proc trace_send {src dst pkt} {
    global tracefile
    puts $tracefile "s [clock seconds] $src -> $dst [type: $pkt]"
}

# Define trace callback for packet receive
proc trace_receive {src dst pkt} {
    global tracefile
    puts $tracefile "r [clock seconds] $dst <- $src [type: $pkt]"
}

# Define trace callback for dropped packets
proc trace_drop {src pkt reason} {
    global tracefile
    puts $tracefile "D [clock seconds] $src [type: $pkt] reason: $reason"
}

# Register trace callbacks to capture events
for {set i 0} {$i < $val(nn)} {incr i} {
    $node_($i) set callback-send [list trace_send]
    $node_($i) set callback-receive [list trace_receive]
    $node_($i) set callback-drop [list trace_drop]
}

# Simulation end
$ns at $val(stop) "stop"
$ns at $val(stop) "$ns flush-trace"
#$ns at [expr $val(stop)+1.0] "nam out.nam &"
$ns at [expr $val(stop)+2.0] "exit"

# Stop procedure
proc stop {} {
    global ns tracefile namfile
    $ns flush-trace
    close $tracefile
 #   close $namfile
    exit 0
}

$ns run


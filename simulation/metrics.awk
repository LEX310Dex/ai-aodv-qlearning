BEGIN {
    # Initialize counters and variables
    throughput = 0      # Total bytes received
    totalPackets = 0    # Total number of packets sent
    packetLoss = 0      # Total packet loss
    totalDelay = 0      # Total delay in milliseconds
    totalReplies = 0    # Total route reply packets
    totalRequests = 0   # Total route request packets
    totalDrops = 0      # Total dropped packets
    totalErrors = 0     # Total error packets
    startTime = 0       # Start time of the simulation (for time normalization)
    endTime = 0         # End time of the simulation
}

# Process each line of the trace file
{
    if ($1 == "r") {
        # Received packet: r time dst <- src [type: pkt] (REQUEST/REPLY/ERROR)
        # Example: r 1.000948084 _16_ RTR --- 0 AODV 48 [0 ffffffff 5 800] ------- [5:255 -1:255 30 0] [0x2 1 1 [6 0] [5 4]] (REQUEST)
        time = $2
        dst = $3
        pktType = $(NF)  # The last field should contain (REQUEST), (REPLY), or (ERROR)
        
        # Track total number of packets sent
        totalPackets++
        
        # Track the type of packet (Route Request, Route Reply, or Error)
        if (pktType == "(REQUEST)") {
            totalRequests++
        } else if (pktType == "(REPLY)") {
            totalReplies++
        } else if (pktType == "(ERROR)") {
            totalErrors++
        }
        
        # Calculate throughput: Sum of all received packets' sizes (in bytes)
        packetSize = $8  # Assume the packet size is in the 8th column (48 bytes in the example)
        throughput += packetSize  # Add the size to the total throughput
        
        # Track the end time of the simulation
        if (time > endTime) {
            endTime = time
        }

        # Calculate delay for each route request (RREQ) packet
        if (pktType == "(REQUEST)") {
            sendTime[dst] = time  # Store the send time for future delay calculation
        }

        # Calculate delay for received requests and replies
        if (pktType == "(REQUEST)" || pktType == "(REPLY)") {
            delay = time - sendTime[dst]
            if (delay > 0) {
                totalDelay += delay
            }
        }
    }
    
    if ($1 == "D") {
        # Dropped packet: D time src [type: pkt] reason: Drop
        # Example: D 1.500000 1 [type: RREQ] reason: Drop
        totalDrops++
    }
}

END {
    # Calculate throughput in kilobits per second (kbps)
    throughput_kbps = (throughput * 8) / 1000  # Convert bytes to bits and then kbps
    # Calculate packet loss
    packetLoss = totalPackets - (totalRequests + totalReplies)
    # Calculate average end-to-end delay
    avgDelay = totalDelay / totalReplies
    # Calculate routing overhead (number of request + reply packets / total packets)
    routingOverhead = (totalRequests + totalReplies) / totalPackets

    # Print the results
    print "Throughput (kbps):", throughput_kbps
    print "Total Packet Loss:", packetLoss
    print "Average End-to-End Delay (ms):", avgDelay
    print "Routing Overhead (Request + Reply packets / Total packets):", routingOverhead
    print "Total Errors:", totalErrors
}

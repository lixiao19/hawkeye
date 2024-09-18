## NS-3 simulator for Hawkeye

Our simulator is based on the [RDMA simulator for HPCC](https://github.com/alibaba-edu/High-Precision-Congestion-Control). It is based on NS-3 version 3.17.


### Build
```
cd simulation
./waf configure
```

Please note if gcc version > 5, compilation will fail due to some ns3 code style.  If this what you encounter, please use:

`CC='gcc-5' CXX='g++-5' ./waf configure`

### Experiment setup
Please see `simulation/mix/config.txt` for example. 

We provide setup examples for diagnosing two types of NPA: LoRDMA attack and PFC deadlock. You can find them in the simulation/mix directory for LoRDMA attack and the simulation/mix_deadlock directory for PFC deadlock. 

You can copy the `simulation/mix` directory and modify the configuration files to run the simulation you need.


### Run

```./waf --run 'scratch/third mix/config.txt'```

It will run the example of LoRDMA attack diagnosis. 

The telemetry data reported by the switches will be output in `simulation/mix/data`. In this directory, run 
```python3 graph.py``` 
to construct the provenance graph. The nodes, edges and edge weights of the graph will be output in `telemetry.json`.

You can check the code `simulation/scratch/third.cc` to see the main logic of the simulations. 

To run the example of PFC deadlock diagnosis:

```./waf --run "scratch/third_deadlock mix_deadlock/config.txt```

In the code `simulation/scratch/third_deadlock.cc`, we have modified the routing policies to construct PFC deadlock.

## Detection agent

Detection agent monitors the RTT of a RDMA flow and sends a polling packet when the RTT exceeds the threshold.

### Run

Compile:
```
cd agent
gcc -Wall -O2 -o detection_agent detection_agent.c -libverbs
```

Client side:

```./RDMA_RC_example -g <gid_idx> -d <ib-dev> -u <udp_sport> -t <rtt_threshold> <server_ip>```

Server side:

```./RDMA_RC_example -g <gid_idx> -d <ib-dev>```

Then, an RDMA connection will be established. The client agent monitors the RTT of the RDMA flow, and when it exceeds `rtt_threshold`, it will send a polling packet with the five-tuple of the monitored flow to trace the relevant switches.


## References

The detection agent is inspired by the following project:

* https://github.com/zhangmenghao/RDMA-Tutorial/
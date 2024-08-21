import os

args = os.sys.argv
dir = args[1]

PORT_ENTRY_SIZE = 6
FLOW_ENTRY_SIZE = 16
PORT_METER_ENTRY_SIZE = 2

port_telemetry_size = 0
flow_telemetry_size = 0
port_meter_size = 0



for i in range(128, 148):
    with open(dir+"/telemetry_"+str(i)+".txt", 'r') as f:
        lines = f.readlines()
        lines.append("\n")
        for line_idx in range(len(lines)):
            line = lines[line_idx]
            if line.startswith("port telemetry data"):
                if lines[line_idx+2].split()[0] != "0" or lines[line_idx+2].split()[1] != "0" or lines[line_idx+2].split()[2] != "0":
                    port_telemetry_size += PORT_ENTRY_SIZE
            if line.startswith("portToPortBytes"):
                if lines[line_idx+1].split()[0] != "0":
                    port_meter_size += PORT_METER_ENTRY_SIZE
            if len(line.split()) == 11 and line.split()[0] != "flowIdx":
                flow_telemetry_size += FLOW_ENTRY_SIZE


print("port telemetry size: ", port_telemetry_size)
print("flow telemetry size: ", flow_telemetry_size)
print("port meter size: ", port_meter_size)
print("total telemetry size: ", port_telemetry_size+flow_telemetry_size+port_meter_size)
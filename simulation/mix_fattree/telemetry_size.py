

PORT_ENTRY_SIZE = 12
FLOW_ENTRY_SIZE = 200
PORT_METER_ENTRY_SIZE = 4

port_telemetry_size = 0
flow_telemetry_size = 0
port_meter_size = 0



for i in range(128, 148):
    with open("data/telemetry_"+str(i)+".txt", 'r') as f:
        lines = f.readlines()
        lines.append("\n")
        for line in lines:
            if line.startswith("port telemetry data"):
                port_telemetry_size += PORT_ENTRY_SIZE
            if line.startswith("portToPortBytes"):
                port_meter_size += PORT_METER_ENTRY_SIZE
            if len(line.split()) == 11:
                flow_telemetry_size += FLOW_ENTRY_SIZE


print("port telemetry size: ", port_telemetry_size)
print("flow telemetry size: ", flow_telemetry_size)
print("port meter size: ", port_meter_size)
import sys
import random
import json


dir = sys.argv[1]

switch_list = []
switch_dict = {}

for swicth_id in switch_list:
    f = open(dir+"/telemetry_"+str(swicth_id)+".txt", 'r')
    lines = f.readlines()
    lines.append("\n")
    lines.append("time 9999999999\n")
    lines.append("\n")
    f.close()

    switch_dict[str(swicth_id)] = {}

    flows = []
    pktnums = []
    pausenums = []
    queuedepths = []
    porttelemetry = {}
    porttelemetry_last = {}
    trafficmeter = {}
    inport = -1

    def simulate_queue():
        global flows, pktnums, pausenums, queuedepths
        flownum = len(flows)
        if flownum == 0:
            return
        ptrs = [0] * flownum
        pkt_list = []
        pkt_waitfor = []
        degree = {}

        for flow_id in range(flownum):
            degree[flows[flow_id]] = 0
            pkt_waitfor.append([])
            for flow_id1 in range(flownum):
                pkt_waitfor[flow_id].append(0)
        
        while True:
            rela_ptrs = [ ptr/pktnum for ptr, pktnum in zip(ptrs, pktnums)]
            if(min(rela_ptrs) >= 1):
                break
            max_idx = rela_ptrs.index(min(rela_ptrs))
            ptrs[max_idx] += 1
            pkt_list.append(max_idx)

        for pkt_id in range(len(pkt_list)):
            queuedepth = queuedepths[pkt_list[pkt_id]]
            for i in range(1, queuedepth + 1):
                if pkt_id - i < 0:
                    break
                pkt_waitfor[pkt_list[pkt_id]][pkt_list[pkt_id - i]] += 1

        for flow_idx in range(flownum):
            for flow_idx1 in range(flownum):
                pkt_waitfor[flow_idx][flow_idx1] = round(pkt_waitfor[flow_idx][flow_idx1] / pktnums[flow_idx], 1)
        pkt_waitfor = [dict(zip(flows, pkt_waitfor[flow_idx])) for flow_idx in range(flownum)]
        pkt_waitfor = dict(zip(flows, pkt_waitfor))

        for flow in flows:
            for flow1 in flows:
                degree[flow] -= pkt_waitfor[flow][flow1]
                degree[flow1] += pkt_waitfor[flow][flow1]

        return {"degree":degree}


        
    teleflag = False
    last = False
    polling = False
    time = "0"
    port = 0
    epoch = "now"

    for line_idx in range(len(lines)):
        line = lines[line_idx]
        
        if line.startswith("time"):
            new_time = line.split()[1]
            new_time = new_time + " " + str(random.random())
            if new_time not in switch_dict[str(swicth_id)].keys() and time != "0":
                switch_dict[str(swicth_id)][time]["inport"] = inport

                if switch_dict[str(swicth_id)][time]["now"] != {}:
                    for key in porttelemetry.keys():
                        if sum(trafficmeter.values()) == 0:
                            porttelemetry[key] = 0
                        else:
                            porttelemetry[key] = porttelemetry[key] * trafficmeter[key] / sum(trafficmeter.values()) * 100
                    switch_dict[str(swicth_id)][time]["now"]["porttelemetry"] = porttelemetry
                if switch_dict[str(swicth_id)][time]["last"] != {}:
                    for key in porttelemetry_last.keys():
                        if sum(trafficmeter.values()) == 0:
                            porttelemetry_last[key] = 0
                        else:
                            porttelemetry_last[key] = porttelemetry_last[key] * trafficmeter[key] / sum(trafficmeter.values()) * 100
                    switch_dict[str(swicth_id)][time]["last"]["porttelemetry"] = porttelemetry_last
                
                porttelemetry = {}
                porttelemetry_last = {}
                trafficmeter = {}
                inport = -1
            switch_dict[str(swicth_id)][new_time] = {"now":{},"last":{}}
            time = new_time
                
        if line.startswith("polling"):
            polling = True
            continue
        if line.startswith("signal"):
            polling = False
            continue
        if line.startswith("epoch"):
            epoch = "now"
            last = False
            continue
        if line.startswith("last"):
            epoch = "last"
            last = True
            continue
        if polling:
            continue
        if last:
            pass
        
        if teleflag and line == '\n':
            teleflag = False
            degrees = simulate_queue()
            if degrees is not None:
                switch_dict[str(swicth_id)][time][epoch][port] = degrees
            flows = []
            pktnums = []
            pausenums = []
            queuedepths = []
            continue

        if line.startswith("flow telemetry data for port"):
            port = line.split()[-1]
            teleflag = True
            continue
        if line.startswith("port telemetry data for port"):
            port = line.split()[-1]
            if not last:
                if lines[line_idx+2].split()[2] == "0":
                    porttelemetry[line[:-1].split()[-1]] = 0
                else:
                    porttelemetry[line[:-1].split()[-1]] = int(lines[line_idx+2].split()[0])/int(lines[line_idx+2].split()[2])
            else:
                if lines[line_idx+2].split()[2] == "0":
                    porttelemetry_last[line[:-1].split()[-1]] = 0
                else:
                    porttelemetry_last[line[:-1].split()[-1]] = int(lines[line_idx+2].split()[0])/int(lines[line_idx+2].split()[2])
            continue
        if line.startswith("traffic meter form port"):
            trafficmeter[line[:-1].split()[7]] = int(lines[line_idx+2][:-1])
            inport = line[:-1].split()[4]
            continue
        if line.startswith("flowIdx srcIp dstIp srcPort dstPort protocol"):
            continue
        if teleflag:
            flows.append(line.split()[1]+"->"+line.split()[2])
            pktnums.append(int(line.split()[8]))
            pausenums.append(int(line.split()[10]))
            if (int(line.split()[8])-int(line.split()[10])) == 0:
                queuedepths.append(0)
            else:
                queuedepths.append(int(int(line.split()[9]) / (int(line.split()[8])-int(line.split()[10]))))


with open(dir+'/all.json', 'w') as f:
    json.dump(switch_dict, f)


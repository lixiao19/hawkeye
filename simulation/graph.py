import sys
import os
import matplotlib.pyplot as plt
import networkx as nx

dir = sys.argv[1]

switch_dict = {}

#遍历每个switch的telemetry文件，生成各个switch上的graph
for swicth_id in range(128, 136):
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

    # 模拟队列，计算流之间waitfor关系和degree
    def simulate_queue():
        global flows, pktnums, pausenums, queuedepths
        flownum = len(flows)
        if flownum == 0:
            return
        ptrs = [0] * flownum
        pkt_list = []
        pkt_waitfor = []
        degree = {}
        # 初始化degree和waitfor
        for flow_id in range(flownum):
            degree[flows[flow_id]] = 0
            pkt_waitfor.append([])
            for flow_id1 in range(flownum):
                pkt_waitfor[flow_id].append(0)
        
        #模拟pkt_list队列，每个元素为流id
        while True:
            rela_ptrs = [ ptr/pktnum for ptr, pktnum in zip(ptrs, pktnums)]
            if(min(rela_ptrs) >= 1):
                break
            max_idx = rela_ptrs.index(min(rela_ptrs))
            ptrs[max_idx] += 1
            pkt_list.append(max_idx)

        #计算流之间的waitfor关系
        for pkt_id in range(len(pkt_list)):
            queuedepth = queuedepths[pkt_list[pkt_id]]
            for i in range(1, queuedepth + 1):
                if pkt_id - i < 0:
                    break
                pkt_waitfor[pkt_list[pkt_id]][pkt_list[pkt_id - i]] += 1

        # 计算waitfor平均值
        for flow_idx in range(flownum):
            for flow_idx1 in range(flownum):
                pkt_waitfor[flow_idx][flow_idx1] = round(pkt_waitfor[flow_idx][flow_idx1] / pktnums[flow_idx], 1)
        pkt_waitfor = [dict(zip(flows, pkt_waitfor[flow_idx])) for flow_idx in range(flownum)]
        pkt_waitfor = dict(zip(flows, pkt_waitfor))

        #计算degree
        for flow in flows:
            for flow1 in flows:
                degree[flow] -= pkt_waitfor[flow][flow1]
                degree[flow1] += pkt_waitfor[flow][flow1]

        # return {"waitfor":pkt_waitfor,"degree":degree}
        return {"degree":degree}


        
    teleflag = False
    last = False
    polling = False
    time = "0"
    port = 0
    epoch = "now"
    #解析Telemetry文件
    for line_idx in range(len(lines)):
        line = lines[line_idx]
        
        if line.startswith("time"):
            new_time = line.split()[1]
            if new_time not in switch_dict[str(swicth_id)].keys():
                # 计算port到port的边权重。假设上游被暂停的包数量为100
                if int(time) > 0 and switch_dict[str(swicth_id)][time]["now"] != {}:
                    for key in porttelemetry.keys():
                        porttelemetry[key] = porttelemetry[key] * trafficmeter[key] / sum(trafficmeter.values()) * 100
                    switch_dict[str(swicth_id)][time]["now"]["porttelemetry"] = porttelemetry
                if int(time) > 0 and switch_dict[str(swicth_id)][time]["last"] != {}:
                    for key in porttelemetry_last.keys():
                        porttelemetry_last[key] = porttelemetry_last[key] * trafficmeter[key] / sum(trafficmeter.values()) * 100
                    switch_dict[str(swicth_id)][time]["last"]["porttelemetry"] = porttelemetry_last

                if int(time) > 0 and switch_dict[str(swicth_id)][time]["now"] != {}:
                    max_key = max(switch_dict[str(swicth_id)][time]["now"]["porttelemetry"], key=switch_dict[str(swicth_id)][time]["now"]["porttelemetry"].get)
                    # for key in list(switch_dict[str(swicth_id)][time]["now"].keys()):
                    #     if key != max_key:
                    #         switch_dict[str(swicth_id)][time]["now"].pop(key)
                if int(time) > 0 and switch_dict[str(swicth_id)][time]["last"] != {}:            
                    max_key = max(switch_dict[str(swicth_id)][time]["last"]["porttelemetry"], key=switch_dict[str(swicth_id)][time]["last"]["porttelemetry"].get)
                    # for key in list(switch_dict[str(swicth_id)][time]["last"].keys()):
                    #     if key != max_key:
                    #         switch_dict[str(swicth_id)][time]["last"].pop(key)
                
                porttelemetry = {}
                porttelemetry_last = {}
                trafficmeter = {}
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
            continue
        if line.startswith("flowIdx srcIp dstIp srcPort dstPort protocol"):
            continue
        if teleflag:
            flows.append(line.split()[1]+"->"+line.split()[2])
            pktnums.append(int(line.split()[8]))
            pausenums.append(int(line.split()[10]))
            queuedepths.append(int(int(line.split()[9]) / (int(line.split()[8])-int(line.split()[10]))))


# 过滤掉空表项
for switch in switch_dict.keys():
    time_list = list(switch_dict[switch].keys())
    for time in time_list:
        if switch_dict[switch][time]["now"] == {} and switch_dict[switch][time]["last"] == {}:
            switch_dict[switch].pop(time)
print(switch_dict)


import json
with open(dir+'/all.json', 'w') as f:
    json.dump(switch_dict, f)


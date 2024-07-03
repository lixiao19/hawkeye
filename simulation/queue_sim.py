import sys

#读取文件args[1]
filename = sys.argv[1]
#打开文件
f = open(filename, 'r')
#读取文件内容
lines = f.readlines()
lines.append("\n")
#关闭文件
f.close()

flows = []
pktnums = []
pausenums = []
queuedepths = []


def simulate_queue():
    global flows, pktnums, pausenums, queuedepths
    flownum = len(flows)
    ptrs = [0] * flownum
    pkt_list = []
    
    while True:
        rela_ptrs = [ ptr/pktnum for ptr, pktnum in zip(ptrs, pktnums)]
        if(min(rela_ptrs) >= 1):
            break
        max_idx = rela_ptrs.index(min(rela_ptrs))
        ptrs[max_idx] += 1
        pkt_list.append(max_idx)

    weights = [0] * flownum
    for pkt_id in range(len(pkt_list)):
        queuedepth = queuedepths[pkt_list[pkt_id]]
        for i in range(1, queuedepth + 1):
            if pkt_id - i < 0:
                break
            weights[pkt_list[pkt_id - i]] += 1
    weights = [weight * (pktnum - pausenum) / pktnum for weight, pktnum, pausenum in zip(weights, pktnums, pausenums)]
    weights = [weight / sum(pktnums) for weight in weights]
    # print(flows)
    # print(weights)
    print(dict(zip(flows, weights)))
    print("flow paused:")
    print(dict(zip(flows, pausenums)))
    # print()

    flows = []
    pktnums = []
    pausenums = []
    queuedepths = []



teleflag = False
for line_idx in range(len(lines)):
    line = lines[line_idx]
    if teleflag and line == '\n':
        teleflag = False
        simulate_queue()
        continue
    if line.startswith("flow telemetry data for port"):
        print(line[:-1]+":")
        teleflag = True
        continue
    if line.startswith("epoch") or line.startswith("last"):
        print()
        print(line[:-1]+":")
        continue
    if line.startswith("port telemetry data for port"):
        print(line[:-1]+":")
        print(int(lines[line_idx+2].split()[0])/int(lines[line_idx+2].split()[2]))
        continue
    if line.startswith("traffic meter form port"):
        print(line[:-1]+":")
        print(lines[line_idx+2][:-1])
        continue
    if line.startswith("flowIdx srcIp dstIp srcPort dstPort protocol"):
        continue
    if teleflag:
        flows.append(line.split()[1]+"->"+line.split()[2])
        pktnums.append(int(line.split()[8]))
        pausenums.append(int(line.split()[10]))
        queuedepths.append(int(int(line.split()[9]) / int(line.split()[8])))



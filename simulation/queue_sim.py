import sys
import os
import matplotlib.pyplot as plt
import networkx as nx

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
            if pkt_list[pkt_id - i] != pkt_list[pkt_id]:
                weights[pkt_list[pkt_id - i]] += 1
    weights = [weight * (pktnum - pausenum) / pktnum for weight, pktnum, pausenum in zip(weights, pktnums, pausenums)]
    # for flow_id in range(flownum):
    #     if sum(pktnums) - pktnums[flow_id] > 0:
    #         weights[flow_id] = weights[flow_id] / (sum(pktnums) - pktnums[flow_id])
    #     else:
    #         weights[flow_id] = 0
    # weights = [weight / sum(pktnums) for weight in weights]
    # print(flows)
    # print(weights)
    print(dict(zip(flows, weights)))
    print("flow paused:")
    print(dict(zip(flows, pausenums)))
    # print()


def simulate_queue_spidermon():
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


    # weights = [weight * (pktnum - pausenum) / pktnum for weight, pktnum, pausenum in zip(weights, pktnums, pausenums)]

    print(pkt_waitfor)
    print("flow paused:")
    print(dict(zip(flows, pausenums)))


    # for flow_idx in range(flownum):
    #     for flow_idx1 in range(flownum):
    #         # pkt_waitfor[flow_idx][flow_idx1] = pkt_waitfor[flow_idx][flow_idx1] / pktnums[flow_idx]
    #         pkt_waitfor[flow_idx][flow_idx1] = round(pkt_waitfor[flow_idx][flow_idx1] / pktnums[flow_idx], 1)

    # print(pkt_waitfor)
    pkt_waitfor = [dict(zip(flows, pkt_waitfor[flow_idx])) for flow_idx in range(flownum)]
    # print(dict(zip(flows, pkt_waitfor)))
    pkt_waitfor = dict(zip(flows, pkt_waitfor))


    for flow in flows:
        for flow1 in flows:
            degree[flow] -= pkt_waitfor[flow][flow1]
            degree[flow1] += pkt_waitfor[flow][flow1]

    print(pkt_waitfor)
    print(degree)


    # G = nx.DiGraph()
    # for node, edges in pkt_waitfor.items():
    #     for edge, weight in edges.items():
    #         G.add_edge(node, edge, weight=weight)


    # # 计算每个节点的入边权重之和减去出边权重之和
    # node_labels = {}
    # for node in G.nodes():
    #     in_weight_sum = sum(weight for eg, edge, weight in G.in_edges(node, data='weight'))
    #     out_weight_sum = sum(weight for eg, edge, weight in G.out_edges(node, data='weight'))
    #     node_labels[node] = f'flow {node[4:5]}:{round(in_weight_sum - out_weight_sum, 1)}'

    # # 绘制图
    # pos = nx.spring_layout(G)
    # nx.draw(G, pos, node_color='skyblue', node_size=1500, edge_color='gray', 
    #         connectionstyle='arc3, rad = 0.1')

    # # 添加节点的标签
    # nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=12, font_color='black', font_weight='bold')

    # # 添加边的权重标签
    # edge_labels = nx.get_edge_attributes(G, 'weight')
    # nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, label_pos=0.3, font_color='red')


    # # 显示图
    # if flownum > 10:
    #     plt.savefig("queue_graph.png")



teleflag = False
for line_idx in range(len(lines)):
    line = lines[line_idx]
    if teleflag and line == '\n':
        teleflag = False
        # simulate_queue()
        simulate_queue_spidermon()
        flows = []
        pktnums = []
        pausenums = []
        queuedepths = []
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
        if lines[line_idx+2].split()[2] == "0":
            print("0")
        else:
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
        queuedepths.append(int(int(line.split()[9]) / (int(line.split()[8])-int(line.split()[10]))))



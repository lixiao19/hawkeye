switch_map = {}

f = open("topology.txt", 'r')
lines = f.readlines()
f.close()

node_num = int(lines[0].split()[0])
link_num = int(lines[0].split()[2])

for idx in range(2, link_num+2):
    line = lines[idx].split()
    src = line[0]
    dst = line[1]
    if src not in switch_map:
        switch_map[src] = []
    if dst not in switch_map:
        switch_map[dst] = []
    switch_map[src].append(dst)
    switch_map[dst].append(src)

for key in switch_map.keys():
    switch_map[key] = {str(idx+1): switch_map[key][idx] for idx in range(len(switch_map[key]))}

import sys
import json
file = sys.argv[1]
switch_info = json.load(open(file, 'r'))

time = 1000000000
for i in range(0, 10):
    graph = {}
    for switch_id in switch_info.keys():
        for timestamp in switch_info[switch_id].keys():
            if int(timestamp.split()[0]) > time and int(timestamp.split()[0]) < time + 10000000:
                last_switch = switch_map[switch_id][switch_info[switch_id][timestamp]["inport"]]
                if int(last_switch) < 128:
                    continue
                last_port = ""
                for port in switch_map[last_switch].keys():
                    if switch_map[last_switch][port] == switch_id:
                        last_port = port
                        break
                if "sw"+last_switch+".p"+last_port not in graph.keys():
                # if True:
                    graph["sw"+last_switch+".p"+last_port] = {}
                # try:
                if switch_info[switch_id][timestamp]["now"] != {}:
                    for port in switch_info[switch_id][timestamp]["now"]["porttelemetry"].keys():
                        if float(switch_info[switch_id][timestamp]["now"]["porttelemetry"][port]) > 10:
                            if "sw"+switch_id+".p"+port not in graph["sw"+last_switch+".p"+last_port].keys():
                                graph["sw"+last_switch+".p"+last_port]["sw"+switch_id+".p"+port] = int(switch_info[switch_id][timestamp]["now"]["porttelemetry"][port])
                else:
                    for port in switch_info[switch_id][timestamp]["last"]["porttelemetry"].keys():
                        if float(switch_info[switch_id][timestamp]["last"]["porttelemetry"][port]) > 10:
                            if "sw"+switch_id+".p"+port not in graph["sw"+last_switch+".p"+last_port].keys():
                                graph["sw"+last_switch+".p"+last_port]["sw"+switch_id+".p"+port] = int(switch_info[switch_id][timestamp]["last"]["porttelemetry"][port])
                # except:
                #     print(switch_info[switch_id][timestamp])
                #     exit(0)
    time = time + 10000000
    if len(graph) < 5: 
        continue
    print(graph)
    import networkx as nx
    import matplotlib.pyplot as plt

    G = nx.DiGraph()
    for key in graph.keys():
        for key1 in graph[key].keys():
            G.add_edge(key, key1, weight=graph[key][key1])
    
    # 设置图的尺寸
    plt.figure(figsize=(20, 20))
    
    # 使用 spring_layout 并固定 k 参数
    pos = nx.planar_layout(G)  # k 值可根据需要调整，seed 是为了结果可重复
    # pos = nx.spring_layout(G, k=20, seed=45)  # k 值可根据需要调整，seed 是为了结果可重复
    
    # 绘制图
    nx.draw(G, pos, with_labels=True, font_weight='bold', node_size=700, node_color='skyblue', font_size=10, width=2, edge_color='gray')
    
    # 绘制边权重
    edge_labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)
    
    # 保存图像
    plt.savefig("graph_64/graph_"+file.split("/")[-1].split(".")[0]+".png")
    plt.close()
    break
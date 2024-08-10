import sys

def cluster_of_host(host):
    if host < 128:
        return int(host / 16)
    elif host > 149:
        return int((host - 150) / 10)
    else:
        raise ValueError("Invalid host number")

def hop_of_flow(src, dst):
    src_cluster = cluster_of_host(src)
    dst_cluster = cluster_of_host(dst)
    if src_cluster == dst_cluster:
        return 1
    elif int(src_cluster / 2) == int(dst_cluster / 2):
        return 3
    else:
        return 5


flow_file = sys.argv[1]

postcard_num = 0
total_pkt_num = 0

with open(flow_file, 'r') as f:
    lines = f.readlines()[1:]
    for line in lines:
        src = int(line.split()[0])
        dst = int(line.split()[1])
        src_cluster = cluster_of_host(src)
        dst_cluster = cluster_of_host(dst)
        flow_size = int(line.split()[4])
        pkt_num = int(flow_size / 1300)

        total_pkt_num += pkt_num
        postcard_num += pkt_num * hop_of_flow(src, dst)


print(15 * postcard_num, postcard_num)
print(postcard_num / total_pkt_num)
print(total_pkt_num)
    
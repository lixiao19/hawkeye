# 3
# 1 32 3 100 10000000 1
# 1 33 3 100 10000000 1
# 2 33 3 100 10000000 1

import numpy as np
import random

def generate_poisson_arrivals(rate, num_events):
    """
    生成基于泊松过程的流到达时间。

    参数:
    rate (float): 平均到达率（每单位时间的事件数）
    num_events (int): 需要生成的事件总数

    返回:
    arrivals (numpy array): 事件的到达时间
    """
    inter_arrival_times = np.random.exponential(1/rate, num_events)
    arrival_times = np.cumsum(inter_arrival_times)
    return arrival_times

def generate_flow_size():
    point = random.randint(0, 100)
    if point < 80:
        return random.randint(10, 10000) * 1000
    elif point < 90:
        return random.randint(10000, 100000) * 1000
    else:
        return random.randint(100000, 300000) * 1000
    

time_list = generate_poisson_arrivals(200/0.01, 200)
# 保留6位小数
time_list = np.round(time_list, 6)
client_list = np.arange(96)


# with open("simuflow.txt", "r") as f:
#     lines = f.readlines()
#     last_num = int(lines[0].strip())
#     lines = lines[1:]
# last_id = 0

# print(200+last_num)
print(200)

for i in range(200):
    time = time_list[i]

    # while last_id < last_num:
    #     # print(lines[last_id].split()[5])
    #     if float(lines[last_id].split()[5]) > 1+time:
    #         break
    #     print(lines[last_id], end="")
    #     last_id += 1
    
    # dest = random.randint(96, 127)
    # #从client_list中随机取一个并删掉
    # client = random.choice(client_list)
    # client_list = np.delete(client_list, np.where(client_list == client))
    # print(client, dest, 3, 100, 20000000, 1+time)
    src = random.randint(0, 127)
    dest = random.randint(0, 127)
    while dest == src:
        dest = random.randint(0, 127)
    print(src, dest, 3, 100, generate_flow_size(), 1+time)
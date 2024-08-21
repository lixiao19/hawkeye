import os

threshold_list = ["40", "50", "60", "70", "80", "100"]
epoch_time_list = ["50", "100", "150", "200", "300", "500", "1000"]

file = open("config_tp.txt", "r")
lines = file.readlines()
file.close()

if not os.path.exists("data"):
    os.makedirs("data")
if not os.path.exists("data_result"):
    os.makedirs("data_result")
if not os.path.exists("config"):
    os.makedirs("config")

for threshold in threshold_list:
    for epoch_time in epoch_time_list:
        config_file = open("config/config_"+threshold+"us_"+epoch_time+"us.txt", "w")
        for line in lines:
            config_file.write(line)
        config_file.write("AGENT_THRESHOLD "+threshold+"\n")
        config_file.write("EPOCH_TIME "+epoch_time+"000\n")
        config_file.write("DIR mix_fattree_inloopdeadlock_50/data/data_"+threshold+"us_"+epoch_time+"us\n")
        config_file.close()
        dir = "data/data_"+threshold+"us_"+epoch_time+"us"
        print(dir)
        if not os.path.exists(dir):
            print("create dir")
            os.makedirs(dir)

#create run_test.sh
file = open("run_test.sh", "w")
file.write("#!/bin/bash\n")
file.write("\n")
file.write("config_files=(")
for threshold in threshold_list:
    for epoch_time in epoch_time_list:
        file.write("\""+threshold+"us_"+epoch_time+"us\" ")
file.write(")\n")
file.write("\n")
file.write("for file in ${config_files[@]}; do\n")
file.write("    ./waf --run \"scratch/third_fattree_deadlock mix_fattree_inloopdeadlock_50/config/config_$file.txt\"\n")
file.write("    python3 graph.py mix_fattree_inloopdeadlock_50/data/data_$file\n")
file.write("    cp mix_fattree_inloopdeadlock_50/data/data_$file/all.json mix_fattree_inloopdeadlock_50/data_result/data_$file.json\n")
file.write("done\n")
file.close()

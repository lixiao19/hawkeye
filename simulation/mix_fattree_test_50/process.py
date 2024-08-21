import json

# file_list=["50us_200us","60us_50us","60us_75us", "60us_100us","60us_150us","60us_200us","60us_500us","60us_1000us","100us_50us","100us_100us","100us_150us","100us_200us","100us_300us","200us_200us"]
file_list = []
threshold_list = ["40", "50", "60", "70", "80", "100"]
epoch_time_list = ["50", "100", "150", "200", "300", "500", "1000"]

for threshold in threshold_list:
    for epoch_time in epoch_time_list:
        file_list.append(threshold+"us_"+epoch_time+"us")


file_list = ["a"]

#依次读取每个文件并解析为json格式
for file in file_list:
    with open("data_result/data_"+file+".json") as f:
    # with open("all.json") as f:
        data = f.read()
        data = json.loads(data)
    true = 0
    total = 0
    for port in data.keys():
        for time in data[port].keys():
            # total += 1
            # if len(data[port][time]["now"].values()) > 3 or len(data[port][time]["last"].values()) > 3:
            #     total += 1
            find_npa = False
            is_npa = False
            if len(data[port][time]["now"].values()) > 0:
                for i in range(len(data[port][time]["now"].values())-1):
                    dict = list(data[port][time]["now"].values())[i]["degree"]
                    if(len(dict.values())) > 3:
                        is_npa = True
                    neg = 0
                    pos = 0
                    for i in dict.values():
                        if i < 0:
                            neg += 1
                        else:
                            pos += 1
                    if pos >= 3 and neg < pos:
                        find_npa = True
            if len(data[port][time]["last"].values()) > 0:
                for i in range(len(data[port][time]["last"].values())-1):
                    dict = list(data[port][time]["last"].values())[i]["degree"]
                    if(len(dict.values())) > 3:
                        is_npa = True
                    neg = 0
                    pos = 0
                    for i in dict.values():
                        if i < 0:
                            neg += 1
                        else:
                            pos += 1
                    if pos >= 3 and neg < pos:
                        find_npa = True
            if find_npa:
                true += 1
            if is_npa:
                total += 1
    print("{file} : {true}/{total}".format(file=file, true=true, total=total))
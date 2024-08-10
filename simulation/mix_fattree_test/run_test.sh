#!/bin/bash

config_files=("50us_200us" "60us_50us" "60us_75us" "60us_100us" "60us_150us" "60us_200us" "60us_500us" "60us_1000us" "100us_50us" "100us_100us" "100us_150us" "100us_200us" "100us_300us" "200us_200us")

for file in ${config_files[@]}; do
    ./waf --run "scratch/third_fattree mix_fattree_test/config_$file.txt"
    mkdir -p mix_fattree_test/data_$file
    python3 queue_sim.py mix_fattree_test/data_$file
done

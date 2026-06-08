#!/bin/bash

# 检查参数是否正确

if [ $# -ne 2 ]; then
    echo "Usage: $0 <n> <wavenumber>"
    exit 1
fi



# 从参数中获取n的值
n=$1
wavenumber=$2
# 运行第一个Python脚本，并传入参数n
/Users/xpji/.conda/envs/py310/bin/python3 MRG_1.py --n $n --planetary_zonal_wavenumber $wavenumber

# 检查第一个脚本是否成功执行
if [ $? -eq 0 ]; then
    # 如果成功，则继续运行后续的两个Python脚本
    /Users/xpji/.conda/envs/py310/bin/python3 MRG_2.py  --n $n --planetary_zonal_wavenumber $wavenumber

    /Users/xpji/.conda/envs/py310/bin/python3 MRG_3.py --n $n --planetary_zonal_wavenumber $wavenumber

else
    echo "Failed to execute MRG_1.py"
    exit 1
fi


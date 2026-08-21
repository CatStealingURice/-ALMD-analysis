#!/bin/bash

# 脚本接收主控脚本传递的输出目录路径。
OUTPUT_DIR=$1

# 脚本进行安全检查。
if [ -z "$OUTPUT_DIR" ]; then
    echo "【错误】未提供输出路径参数！"
    exit 1
fi

echo "      [IE模块] 开始执行能量重算..."

# 脚本执行参数预处理。程序读取当前目录下的 ie.mdp。
gmx grompp -f ie.mdp -c md.gro -p topol.top -n index_final.ndx -o ie.tpr -maxwarn 2 &> grompp_ie.log

# 脚本执行核心能量重算。程序读取居中后的轨迹。
if [ -f "ie.tpr" ]; then
    gmx mdrun -s ie.tpr -rerun md_center.xtc -e ie.edr &> mdrun_ie.log
    
    # 脚本提取能量数据并输出到指定文件夹。
    echo -e "Coul-SR:AMY-LINP\nLJ-SR:AMY-LINP\n0\n" | gmx energy -f ie.edr -o "${OUTPUT_DIR}/ie.xvg" &> /dev/null
    echo "      [IE模块] ie.xvg 成功生成至 ${OUTPUT_DIR}"
else
    echo "      [IE模块错误] ie.tpr 生成失败，请检查 grompp_ie.log"
fi
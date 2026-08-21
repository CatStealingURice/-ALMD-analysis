#!/bin/bash

WORK_DIR=$(pwd)

# 脚本检查主目录下是否存在必需的参数文件。
if [ ! -f "${WORK_DIR}/ie.mdp" ]; then
    echo "【致命错误】: 主目录下未找到 ie.mdp 文件！"
    exit 1
fi

echo "============================================================"
echo " 🚀 开始执行模块化批量分析 (调用外部 run_ie.sh)"
echo " 📊 结果将独立保存至各系统的 analysis_results 目录"
echo "============================================================"

for dir in */; do
    sub_name=$(basename "$dir")
    
    # 脚本过滤无脂质对照组。
    if [[ "$sub_name" == *NL* ]]; then
        echo "⏭️  [跳过] 发现无脂质对照组: ${sub_name}"
        continue
    fi
    
    echo ">>> 正在处理系统: [ ${sub_name} ] ..."
    cd "${WORK_DIR}/${sub_name}" || continue
    
    if [ ! -f "md.xtc" ] || [ ! -f "md.tpr" ]; then
        echo "   [警告] 缺少基础轨迹文件，跳过该体系。"
        cd "${WORK_DIR}"
        continue
    fi
    
    # 脚本在当前系统内创建独立的输出文件夹。
    LOCAL_OUT_DIR="analysis_results"
    mkdir -p "${LOCAL_OUT_DIR}"
    
    # 脚本将 ie.mdp 复制到当前系统目录以供 run_ie.sh 读取。
    cp "${WORK_DIR}/ie.mdp" .
    
    echo "   -> [1/5] 正在重构拓扑索引组..."
    echo -e "2 | 3 | 4\nname 9 AMY\nname 5 LINP\nname 8 Complex\nq\n" | gmx make_ndx -f md.gro -o index_final.ndx &> /dev/null
    
    echo "   -> [2/5] 正在执行轨迹居中处理..."
    if [ ! -f "md_center.xtc" ]; then
        echo -e "AMY\n0\n" | gmx trjconv -s md.tpr -f md.xtc -o md_center.xtc -pbc mol -center -n index_final.ndx &> trjconv.log
    fi

    # 脚本在这里跨层级调用外部的 IE 脚本，并传递本地输出路径。
    echo "   -> [3/5] 正在调用外部脚本计算相互作用能..."
    bash "${WORK_DIR}/run_ie.sh" "${LOCAL_OUT_DIR}"

    echo "   -> [4/6] 正在计算溶剂可及表面积与回转半径(Rg)..."
    echo -e "Complex\nComplex\n" | gmx sasa -f md_center.xtc -s md.tpr -n index_final.ndx -o "${LOCAL_OUT_DIR}/sasa.xvg" -tu ns &> /dev/null
    echo -e "Complex\n" | gmx gyrate -s md.tpr -f md_center.xtc -n index_final.ndx -o "${LOCAL_OUT_DIR}/rg.xvg" &> /dev/null

    echo "   -> [5/6] 正在计算氢键与结构涨落..."
    echo -e "AMY\nLINP\n" | gmx hbond -f md_center.xtc -s md.tpr -n index_final.ndx -num "${LOCAL_OUT_DIR}/hbonds_inter.xvg" &> /dev/null
    echo -e "AMY\nAMY\n" | gmx hbond -f md_center.xtc -s md.tpr -n index_final.ndx -num "${LOCAL_OUT_DIR}/hbonds_intra.xvg" &> /dev/null
    echo -e "Complex\nComplex\n" | gmx rms -s md.tpr -f md_center.xtc -n index_final.ndx -o "${LOCAL_OUT_DIR}/rmsd.xvg" -tu ns &> /dev/null
    echo -e "AMY\n" | gmx rmsf -s md.tpr -f md_center.xtc -n index_final.ndx -o "${LOCAL_OUT_DIR}/rmsf.xvg" -res &> /dev/null

    echo "   -> [6/6] 正在计算径向分布函数(RDF)..."
    echo -e "AMY\nLINP\n" | gmx rdf -s md.tpr -f md_center.xtc -n index_final.ndx -o "${LOCAL_OUT_DIR}/rdf.xvg" &> /dev/null

echo "   -> [7/7] 正在计算糖苷键(键角)、二面角(phi与psi)与O3-C5特征距离..."
    
    # 1. 计算 phi 二面角概率分布 (注意索引文件名已更新)
    echo "phi_dihedrals" | gmx angle -f md_center.xtc -n angles_phi_dihedral.ndx -type dihedral -od "${LOCAL_OUT_DIR}/phi_dist.xvg" &> /dev/null

    # 2. 【新增】计算 psi 二面角概率分布
    echo "psi_dihedrals" | gmx angle -f md_center.xtc -n angles_psi_dihedral.ndx -type dihedral -od "${LOCAL_OUT_DIR}/psi_dist.xvg" &> /dev/null

    # 3. 计算 糖苷键 键角概率分布
    echo "glycosidic_bonds" | gmx angle -f md_center.xtc -n angles_bond.ndx -type angle -od "${LOCAL_OUT_DIR}/bond_angle_dist.xvg" &> /dev/null

    # 4. 计算 O3_n 与 C5_n+3 特征距离随时间的波动
    echo "O3_C5_distances" | gmx distance -f md_center.xtc -s md.tpr -n distances_o3_c5.ndx -oall "${LOCAL_OUT_DIR}/o3_c5_dist.xvg" &> /dev/null

    echo "   [完成] ${sub_name} 分析完毕。"
    echo "------------------------------------------------------------"
    
    # 脚本返回主目录进入下一个循环。
    cd "${WORK_DIR}"
done

echo "🎉 所有系统数据提取完毕！"
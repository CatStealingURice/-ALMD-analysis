import os


def generate_all_ndx(gro_file, sys_dir):
    residue_data = {}

    # 程序读取 gro 文件
    with open(gro_file, 'r') as f:
        lines = f.readlines()

    # 程序遍历原子信息
    for line in lines[2:-1]:
        if len(line) < 20:
            continue

        res_num_str = line[0:5].strip()
        atom_name = line[10:15].strip()
        atom_id_str = line[15:20].strip()

        try:
            res_num = int(res_num_str)
            atom_id = int(atom_id_str)
        except ValueError:
            continue

        if res_num not in residue_data:
            residue_data[res_num] = {}
        residue_data[res_num][atom_name] = atom_id

    res_nums = sorted(list(residue_data.keys()))

    # 【指标1】: 生成 phi 二面角索引 (C4-O4-C1'-O5')
    phi_path = os.path.join(sys_dir, "angles_phi_dihedral.ndx")
    with open(phi_path, 'w') as f:
        f.write("[ phi_dihedrals ]\n")
        for i in range(len(res_nums) - 1):
            c4 = residue_data[res_nums[i]].get("C4")
            o4 = residue_data[res_nums[i]].get("O4")
            c1_next = residue_data[res_nums[i + 1]].get("C1")
            o5_next = residue_data[res_nums[i + 1]].get("O5")
            if c4 and o4 and c1_next and o5_next:
                f.write(f"{c4} {o4} {c1_next} {o5_next}\n")

    # 【指标2】: 生成糖苷键键角索引 (C4-O4-C1')
    bond_path = os.path.join(sys_dir, "angles_bond.ndx")
    with open(bond_path, 'w') as f:
        f.write("[ glycosidic_bonds ]\n")
        for i in range(len(res_nums) - 1):
            c4 = residue_data[res_nums[i]].get("C4")
            o4 = residue_data[res_nums[i]].get("O4")
            c1_next = residue_data[res_nums[i + 1]].get("C1")
            if c4 and o4 and c1_next:
                f.write(f"{c4} {o4} {c1_next}\n")

    # 【指标3】: 生成 O3(n) 与 C5(n+3) 滑动窗口距离索引
    dist_path = os.path.join(sys_dir, "distances_o3_c5.ndx")
    with open(dist_path, 'w') as f:
        f.write("[ O3_C5_distances ]\n")
        gap = 3  # n 与 n+3 的间隔
        for i in range(len(res_nums) - gap):
            o3 = residue_data[res_nums[i]].get("O3")
            c5_target = residue_data[res_nums[i + gap]].get("C5")
            if o3 and c5_target:
                f.write(f"{o3} {c5_target}\n")

    # 【指标4】: 生成 psi 二面角索引 (C5-C4-O4-C1')
    psi_path = os.path.join(sys_dir, "angles_psi_dihedral.ndx")
    with open(psi_path, 'w') as f:
        f.write("[ psi_dihedrals ]\n")
        for i in range(len(res_nums) - 1):
            c5 = residue_data[res_nums[i]].get("C5")
            c4 = residue_data[res_nums[i]].get("C4")
            o4 = residue_data[res_nums[i]].get("O4")
            c1_next = residue_data[res_nums[i + 1]].get("C1")
            if c5 and c4 and o4 and c1_next:
                f.write(f"{c5} {c4} {o4} {c1_next}\n")


# 程序遍历当前目录执行生成任务
current_dir = os.getcwd()
all_items = os.listdir(current_dir)

for item in all_items:
    sys_path = os.path.join(current_dir, item)
    if os.path.isdir(sys_path) and item != "result":
        gro_path = os.path.join(sys_path, "md.gro")
        if os.path.exists(gro_path):
            generate_all_ndx(gro_path, sys_path)
            print(f"[{item}] 成功生成了：PHI二面角、PSI二面角、键角、O3-C5距离 的独立索引文件！")
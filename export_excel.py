import os
import re
import pandas as pd

# --- 动态获取系统文件夹 ---
# 程序会自动扫描当前目录下所有以 L1 结尾的目录
systems = [d for d in os.listdir('.') if os.path.isdir(d) and d.endswith('L1')]

time_files = ["rmsd.xvg", "sasa.xvg", "hbonds_inter.xvg", "hbonds_intra.xvg", "ie.xvg", "rg.xvg", "o3_c5_dist.xvg"]
res_files = ["rmsf.xvg"]
dist_files = ["rdf.xvg"]
# 【核心修改点】：在角度文件列表中加入新生成的 "psi_dist.xvg"
angle_files = ["phi_dist.xvg", "psi_dist.xvg", "bond_angle_dist.xvg"]


def parse_xvg(file_path, file_prefix):
    """程序动态解析XVG文件并强制对齐精度。"""
    x_label_raw = "X_Axis"
    y_label = "Y_Axis"
    legends = {}
    data = []

    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith('#'):
                continue
            elif line.startswith('@'):
                if 'xaxis' in line and 'label' in line:
                    match = re.search(r'label\s+"([^"]+)"', line)
                    if match:
                        x_label_raw = match.group(1)
                elif 'yaxis' in line and 'label' in line:
                    match = re.search(r'label\s+"([^"]+)"', line)
                    if match:
                        y_label = match.group(1)
                elif re.match(r'@\s*s\d+\s+legend', line):
                    match_idx = re.search(r'@\s*s(\d+)\s+legend', line)
                    match_leg = re.search(r'legend\s+"([^"]+)"', line)
                    if match_idx and match_leg:
                        idx = int(match_idx.group(1))
                        legends[idx] = match_leg.group(1)
            else:
                parts = line.split()
                if len(parts) >= 2:
                    data.append([float(p) for p in parts])

    if not data:
        return None, None

    df = pd.DataFrame(data)
    final_x_label = x_label_raw

    # 程序智能识别自变量类型并处理精度
    if "Time" in x_label_raw or "time" in x_label_raw:
        final_x_label = "Time (ns)"
        if "ps" in x_label_raw:
            df[0] = df[0] / 1000.0
        df[0] = df[0].round(4)
    elif "Residue" in x_label_raw:
        df[0] = df[0].astype(int)
    elif "Angle" in x_label_raw or "degrees" in x_label_raw:
        final_x_label = "Angle (degrees)"
        df[0] = df[0].round(2)  # 角度通常保留两位小数即可
    else:
        df[0] = df[0].round(4)

    col_names = [final_x_label]
    num_y_cols = df.shape[1] - 1

    for i in range(num_y_cols):
        if i in legends:
            col_names.append(f"{file_prefix}_{legends[i]}")
        else:
            if num_y_cols == 1:
                col_names.append(f"{file_prefix}_{y_label}")
            else:
                col_names.append(f"{file_prefix}_Y{i + 1}")

    df.columns = col_names
    return df, final_x_label


def process_file_group(sys_name, file_list, output_suffix):
    """程序将特定文件夹内的数据合并为Excel表。"""
    result_dir = os.path.join(sys_name, "analysis_results")
    if not os.path.exists(result_dir):
        print(f"程序未找到目录: {result_dir}")
        return

    merged_df = None
    common_x_label = None

    for filename in file_list:
        file_path = os.path.join(result_dir, filename)
        if os.path.exists(file_path):
            base_prefix = filename.split('.')[0].capitalize()
            df, x_label = parse_xvg(file_path, base_prefix)

            if df is not None:
                if merged_df is None:
                    merged_df = df
                    common_x_label = x_label
                else:
                    merged_df = pd.merge(merged_df, df, on=common_x_label, how='outer')

    if merged_df is not None:
        excel_name = os.path.join(result_dir, f"{sys_name}_{output_suffix}_analysis.xlsx")
        merged_df.to_excel(excel_name, index=False)
        print(f"程序成功导出表格: {excel_name}")


if not systems:
    print("❌ 错误：没有找到以 'L1' 结尾的文件夹。")
else:
    for sys in systems:
        print(f"程序正在汇总 {sys} 的所有数据...")
        process_file_group(sys, time_files, "Time")
        process_file_group(sys, res_files, "Residue")
        process_file_group(sys, dist_files, "Distance")
        process_file_group(sys, angle_files, "Angle")

print("🎉 程序已完成所有数据的终极清洗与 Excel 导出！")
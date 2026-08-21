# ALMD analysis workflow

Minimal public analysis code for **ALMD (Amylose-Linoleic Acid Molecular Dynamics)**.

## Public scope

This repository contains only the scripts needed to regenerate the trajectory-derived descriptors discussed in the associated manuscript. Coordinate builders, private batch configuration, workstation paths, raw source templates, and simulation-launch automation are intentionally excluded.

## Files

- `gdn.py`: generates glycosidic angle/dihedral and O3-C5 distance index files from `md.gro`.
- `data_process.sh`: creates the centred trajectory and regenerates structural descriptors.
- `run_ie.sh`: reruns the short-range amylose-linoleic-acid interaction-energy calculation.
- `export_excel.py`: combines regenerated XVG files into analysis workbooks.
- `ie.mdp`: necessary GROMACS input for the interaction-energy rerun.

## Requirements

- GROMACS 2025.2
- Bash and standard Unix command-line tools
- Python 3
- Python packages in `requirements.txt`

## Use

Place the scripts, `ie.mdp`, and the extracted public `SYSTEM_ID/` directories in one working directory. Run:

```bash
python3 gdn.py
bash data_process.sh
python3 export_excel.py
```

The workflow writes regenerated results under each L1 system's `analysis_results/` directory. Review all automatically generated GROMACS selection groups before unattended reuse. The public data archive intentionally does not include these derived outputs.

## Licence

MIT License. See `LICENSE`.

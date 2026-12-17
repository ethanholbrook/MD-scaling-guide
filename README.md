# MD scaling guide

[Open the interactive plot](https://ethanholbrook.github.io/md-scaling-guide/) to compare how many timesteps two potential and hardware combinations can run in a wall-time budget. Open `index.html` locally for offline use.

1. Choose a potential and hardware for each line. Each rate is in **million atom-timesteps per second** for the selected allocation.
2. Set the wall hours. Click or drag across the plot, or enter an atom count in millions. Points below a line fit its compute budget. Memory and scaling limits can rule out points inside that region.
3. Switch to physical time to enter a timestep in fs for each setup. The default is illustrative. Use your system’s physical mapping for reduced units.
4. Choose **Custom run** to use your own aggregate rate. For 2 million atoms over 1,000 steps in 100 seconds, enter 20 and keep allocation copies at one. No data is uploaded.

## Reference measurements

The [LAMMPS performance dashboard](https://dashboard.lammps.org/performance.html) supplies the following snapshot. Rates are in million atom-timesteps/s. Source values can change nightly.

| Potential | V100 rate | GPU test atoms | Dual Xeon rate | CPU test atoms |
|---|---:|---:|---:|---:|
| EAM | 93.72 | 8,192,000 | 22.65 | 256,000 |
| ReaxFF | 3.028 | 259,840 | 0.3533 | 129,920 |
| Tersoff | 277.3 | 8,192,000 | 21.14 | 256,000 |
| Lennard-Jones | 151.5 | 8,192,000 | 59.54 | 256,000 |

- 16 Dec 2026, `43bce186fd` — one NVIDIA V100-SXM2 16 GB, best of concurrent single-GPU runs, 1 × 4 layout, `{eam,reaxff,tersoff,lj}-large-double-kokkos-cuda-half`.
- 14 Dec 2026, `e6dfbdf57f` — two Intel Xeon Gold 6248 sockets, 40 × 1 layout, `{eam,reaxff,tersoff,lj}-gcc-2socket`.

These runs differ in problem size and software. They illustrate throughput for specific workloads. Validate projections with a pilot using similar atoms per device, force field, precision, neighbor settings and output cadence.

## Contribute a benchmark


Use [contribution_template.csv](contribution_template.csv) for any MD engine. Each row represents one measured timing block. Keep projections separate.

For LAMMPS, run this from the repository root with Python 3.8 or newer. Use a separate invocation for each node count and timestep.

```sh
python3 scripts/extract_lammps.py --series example --nodes 2 --timestep-fs 0.5 log.lammps > draft.csv
```

The script reads positive-duration loop summaries in file order. It leaves paths out of the CSV. Review the rows locally before sharing.

- Remove minimizations, warmups and unrelated runs. Give each row a unique run ID. Use a common series ID for comparable runs.
- Set experiment to strong scaling (fixed total atoms), weak scaling (fixed atoms per node) or single run. Describe the role of each run, such as baseline or repeat.
- Fill in machine, accelerator model and count, MPI ranks and grid, engine version, backend, precision, potential family and parameter set, workload and output cadence. Leave unknowns blank. Record timing percentages on a 0–100 scale.
- Check that you can publish the measurements and attribution. Remove sensitive details and set `public_release` to `approved` only for cleared rows. Keep pending rows and raw logs out of public commits.
- Submit the reviewed CSV in a pull request under `data/<series_id>.csv`. Explain what changed across the sweep and any timing limitations.

## Units and assumptions

Multiply the reference rate by the number of hardware units for ideal linear scaling. Divide the resulting million atom-timesteps/s by millions of atoms to get steps/s. Multiply by wall seconds and round down to complete steps. Physical time in ps equals steps × timestep in fs ÷ 1,000.

The graph assumes continuous progress and constant throughput. Storage uses decimal GB for the specified number of binary frames, excluding headers, topology, restarts and compression.

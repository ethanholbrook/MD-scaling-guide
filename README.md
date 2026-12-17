# MD scaling guide

How many atoms can you simulate in a day? Start with a short run on your hardware and use the [calculator](https://ethanholbrook.github.io/md-scaling-guide/) to estimate wall time, node-hours, physical time and trajectory storage.

## Try the calculator

For offline use, download or clone this repository and open `index.html` in a browser. Everything runs locally. The defaults are synthetic. No measured benchmarks are bundled yet.

1. Enter the pilot atom count **in millions**, timed steps, loop time in seconds and allocated nodes. For LAMMPS, use one matching `Loop time` line and the node count from your job allocation.
2. Set the target timestep in femtoseconds, atom count, duration in picoseconds, nodes and wall budget. Adjust density and thickness to convert atom counts into cube and film dimensions.
3. Compare the orange target with the solid curve. Points below the curve fit the compute budget under the chosen assumptions. Check memory separately.

For example, 2 million atoms over 1,000 steps in 100 seconds on 2 nodes gives **10 million atom-steps/s/node**. At 75% of that rate, 20 million atoms for 100 ps at 0.5 fs takes **9.26 hours on 16 nodes** (148.15 node-hours).

The retained rate is a scenario you choose. Match the potential, hardware, precision, workload, output frequency and atoms per node as closely as possible. Rerun a pilot if any of these change substantially. A short timing block can miss neighbor rebuilds, charge equilibration variability or output costs.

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

Rate = million atoms × timed steps ÷ loop seconds ÷ nodes. Target steps = physical time (ps) × 1,000 ÷ timestep (fs), rounded up. Node-hours = million atoms × target steps ÷ retained rate ÷ 3,600.

Storage counts an initial frame and each subsequent scheduled frame. Binary payload estimates exclude headers, topology, restarts and compression. Text dumps can differ substantially. Measure a representative frame for file-system planning.

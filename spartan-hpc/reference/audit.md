# Auditing a repo's Slurm scripts

The audit compares what each script asks for with what its jobs used, and checks each script against Spartan's rules.
It reads; edits and submissions come afterwards, each confirmed by the user.

## Steps

1. **Inventory.** Find every submit path: `*.slurm`, `*.sbatch`, shell scripts calling `sbatch`, `--wrap` one-liners, and workflow configs (Snakemake, Nextflow, Cromwell). For each, record partition, account, cores, memory, time, array range, GPUs, and how the environment is set up. Done when every file that can submit a job is in the table.
2. **Measure.** In one call, list the user's recent jobs (Spartan accepts a window of up to 30 days):
   `sacct -u $USER -S now-30days -X -n -P -o JobID,JobName,Partition,State,Elapsed,Timelimit,AllocCPUS,ReqMem`
   Group the rows by job name and state, keeping the longest elapsed time per group. Counts of `OUT_OF_MEMORY`, `TIMEOUT` and `FAILED` are findings in themselves.
   Then run `seff <id>` on the longest completed run of each job name, and on its heaviest array task where tasks differ, since the request must cover the worst legitimate case. For a job running at the time, `my-job-stats -j <id> -a`. Done when every script has measured numbers or is marked "no run found".
3. **Check** each script against the checklist. Done when every item is marked pass, fail or not applicable for every script.
4. **Report** one table (script, requested, used, efficiency, proposed request) and the failed checks ordered by cost: rule breaches first, then wasted allocation, then robustness. For each proposed change give the measured number behind it.
5. **Apply** only what the user picks. Validate each edited script with `bash -n` and `sbatch --test-only`.

## Checklist

Rules:

- [ ] Nothing runs compute on the login node (launchers only submit, sync environments and move files).
- [ ] No `ssh` or `scp` from Spartan to other hosts, in jobs or launchers. Git remotes are exempt: HTTPS preferred, SSH accepted where needed.
- [ ] No job opens a port without checking it is free and protecting it.
- [ ] Each request fits its partition's wall time, per-user quota and node size.
- [ ] No private keys, tokens or passwords in scripts or checked-in config; private keys on Spartan have a passphrase.
- [ ] No `--account`, `--mail-user` or `--mail-type` hardcoded in committed scripts or launchers; they come from a gitignored `hpc.env` through `scripts/hpc_sbatch` (see [`hpc-env.md`](hpc-env.md)).
- [ ] No password, key or login is shared between people (a key that is not the user's own, a password in a team note); each person uses their own account.

Allocation:

- [ ] `--partition` and `--time` are explicit.
- [ ] Single-node CPU jobs that fit a cascade node list `--partition=sapphire,cascade`, unless they are timing runs or use code built for Sapphire Rapids.
- [ ] Cores requested match cores kept busy (CPU efficiency above about 75%). A step described as single-threaded asks for one core.
- [ ] Thread variables or the program's own parallel flag are set from `$SLURM_CPUS_PER_TASK`; nothing hardcodes a core count that differs from the request.
- [ ] Non-MPI jobs have `--nodes=1 --ntasks=1`.
- [ ] `--mem` is near measured peak plus 20%.
- [ ] `--time` comes from measured runtime plus about 25%, with the measurement cited in a comment.
- [ ] GPU jobs have evidence of a speed-up over CPU and of GPU utilisation; long ones stay at 48 h or less through checkpointing.
- [ ] GPU `--time` sits in the lowest QoS tier that fits the measured runtime plus margin.
- [ ] Arrays submit only indices that do work, and use `%N` where tasks contend for a file, licence or disk.

Robustness:

- [ ] Environment setup (`uv sync`, `pip install`, conda create) runs once before submission; jobs use the built environment (`uv run --no-sync`).
- [ ] Concurrent tasks write separate files; shared outputs are produced by a merge job.
- [ ] The `--output` directory exists before submission, and log names carry the job and array IDs.
- [ ] `set -euo pipefail`, with the usage report in an `EXIT` trap.
- [ ] Dependency chains use `--parsable` IDs and `--kill-on-invalid-dep=yes`.
- [ ] Long jobs can resume from partial output, and say so.
- [ ] `module purge` precedes module loads; conda jobs load no other modules.

Storage:

- [ ] Checkout, environment and caches (`.venv`, uv/pip/conda caches, compile caches) sit in project storage, with home under its 50 GB.
- [ ] I/O-heavy steps stage to `/tmp` with `--tmp`.
- [ ] Results come back to the Mac by `rsync` pull, and large finished outputs have an archive destination.

# Templates and submission patterns

| Job | Start from |
|---|---|
| One program using several cores on one node (OpenMP, BLAS, Python multiprocessing, R parallel) | [`../templates/threaded.slurm`](../templates/threaded.slurm) |
| Many independent runs over files, corpora or parameters | [`../templates/array.slurm`](../templates/array.slurm) |
| GPU training or inference | [`../templates/gpu.slurm`](../templates/gpu.slurm) |
| MPI across nodes | [`../templates/mpi.slurm`](../templates/mpi.slurm) |
| A job longer than the partition allows, by a program that saves state on a signal | [`../templates/resumable.slurm`](../templates/resumable.slurm) |

Every template shares one skeleton, and a script written without a template keeps it:

1. `#!/bin/bash`, then all `#SBATCH` lines, then commands. A directive placed after the first command is silently ignored.
2. `set -euo pipefail` and `trap 'my-job-stats -a -n -s || true' EXIT`, so the usage report is written even when the program fails.
3. `cd "$SLURM_SUBMIT_DIR"` and a relative `--output` under `logs/`. Slurm does not create that directory; a job whose log directory is missing fails at once with no log.
4. Thread variables set from `$SLURM_CPUS_PER_TASK`.
5. `module purge`, then the toolchain, then modules; or one conda environment and no modules.

`resumable.slurm` submits more jobs from inside a job.
The user's yes to the first `sbatch` covers the whole chain, so state the cap (`MAX_RESUBMITS`) and the longest total run (cap plus one, times `--time`) when asking.
Each resubmission has its own job ID, printed at the end of the previous log; a wait on the first ID ends when the first piece does.
The checkpointing method is in [`software.md`](software.md).

The templates carry no `--account` or job e-mail line: those come from the repo's gitignored `hpc.env` through `scripts/hpc_sbatch` ([`hpc-env.md`](hpc-env.md)), and in a repo without it from the user's default account.
Log name tokens: `%x` job name, `%j` job ID, `%A_%a` array job and task, `%N` node.

## Worked examples

Before writing a job for a named application, look in `/apps/examples/<Application>` and its subdirectories (`ls /apps/examples` lists the applications).

- Prefer files whose names start with 2022 or later; their modules match the installed toolchains. Skip `RHEL7/`, `2015*` and `2019*`. For a file with no year prefix, judge it by whether the modules it loads still exist.
- Take the module line, the command and the input files. Take resources, partition and thread settings from the templates above, since examples often omit them or name partitions ordinary users cannot use.
- Confirm each module with `module spider` before using it.

## Arrays

- The highest array index is 9999.
- `--array=0-31`, `--array=1,2,5,19`, `--array=1-7:2` (step), `--array=0-99%10` (ten at a time), `--array=0-9%1` (strictly one after another).
- Array tasks run in any order and possibly all at once. Each task writes its own files; tasks that would rewrite one shared file get a merge job after the array instead.
- Environment setup (`uv sync`, `pip install`, building a cache) happens once before submission, never inside the tasks, where concurrent copies race.
- Submit only the indices that have work: `sbatch --array=3,7 script.slurm` on the command line overrides the directive, which also reruns just the failed tasks.

## Dependency chains

```bash
first=$(sbatch --parsable fit.slurm)
second=$(sbatch --parsable --dependency=afterok:$first --kill-on-invalid-dep=yes simulate.slurm)
sbatch --dependency=afterok:$second --kill-on-invalid-dep=yes summarise.slurm
```

| Type | The job starts when the listed jobs have |
|---|---|
| `afterok:a:b` | all finished with exit code 0 |
| `afterany:a` | finished in any state |
| `afternotok:a` | failed |
| `after:a` | started |
| `singleton` | no other job with the same name and user is running |

An array as a dependency means every task of it.
Without `--kill-on-invalid-dep=yes`, a job whose parent failed stays queued forever with reason `DependencyNeverSatisfied`.
In a repo with `scripts/hpc_sbatch`, each `sbatch` above is `scripts/hpc_sbatch`.
A chain is several `sbatch` calls: put them in a launcher script in the repo and show the user the whole launcher before its first run. Once it is checked in, later runs follow the launcher exception in house rule 2.

## Small jobs without a script file

```bash
scripts/hpc_sbatch --parsable --partition=sapphire,cascade --ntasks=1 --cpus-per-task=1 \
  --mem=8G --time=01:00:00 --output=logs/%x-%j.log --job-name=summarise \
  --wrap "python summarise.py"
```

## Trials and interactive sessions

A trial run to measure runtime and memory is an ordinary `sbatch` with a small input and a short `--time`; `--partition=interactive` (up to 8 cores, 72 GB, 2 days, one running job) usually starts immediately.

`sinteractive` gives a shell on a compute node and needs a terminal, so it is the user's to open in their own SSH session:

```bash
sinteractive -p interactive --time=01:00:00 --cpus-per-task=4
sinteractive -p sapphire --time=0-08:00:00 --cpus-per-task=8 --mem=64G
```

Login nodes can be restarted without notice, which ends interactive sessions; batch is the intended way to work.
To look inside a running job, one command at a time: `srun --jobid <id> --overlap nvidia-smi` or `srun --jobid <id> --overlap top -b -n 1`.

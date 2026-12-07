---
name: spartan-hpc
description: Spartan, the University of Melbourne HPC cluster (Slurm), reached over the `hpc` SSH alias. Use when writing or checking a Slurm job script for Spartan, submitting, monitoring or cancelling jobs there, explaining a pending, slow or failed job, choosing a partition or resource request, auditing a repo's existing .slurm scripts, moving data to or from Spartan, or setting up software environments on it.
---

# Spartan HPC

Spartan is a shared Slurm cluster.
Claude works from the user's Mac and reaches it with discrete commands over the SSH alias `hpc`.
Everything done there runs under the user's login, and the user is accountable for it, so the house rules below bind every command.

Two entry points:

- **A job** to write, submit, watch or debug: follow [Workflow](#workflow).
- **An audit** of a repo's existing Slurm scripts: follow [`reference/audit.md`](reference/audit.md).

## House rules

1. **One command per connection.** Each call is `ssh -o BatchMode=yes hpc '<command>'`, short, and finished when it returns. Work that outlives the call goes through Slurm; nothing else is left running on Spartan (no `tmux`, `nohup`, background processes, tunnels or port forwards).
2. **Confirm before changing anything.** Queries (`squeue`, `sinfo`, `sacct`, `my-job-stats`, `ls`, `cat`) run freely. Show the exact command and wait for the user's yes before `sbatch`, `scancel`, any delete or overwrite on Spartan, and any `rsync --delete`.
   **Launcher exception:** when the user asks for a run and the repo has its own launcher (a checked-in script that submits its jobs, such as `scripts/run_pipeline_hpc.sh`), run that launcher without asking, then report the command used and the job IDs. Read the launcher first: an invocation that deletes or overwrites files (a `--force` style flag, an `rm` in the path taken) still needs the user's yes, as does a launcher written or edited in the current session.
3. **Login nodes are for housekeeping**: editing, moving files, Slurm commands, and package installs (`pip install` in a venv, `uv sync`, `install.packages()`). Every program run, tests and "quick checks" included, goes through `sbatch`.
4. **Check sparingly.** Look at a job when the user asks or at an interval matched to its length (minutes for a short job, hours for a long one), one query each time.
5. **Software comes from modules, a venv, conda or Apptainer** in the user's own space. `sudo`, `apt`/`yum`, Docker, `conda init` and `pip install --user` are all off the table.
6. **Connections start at the Mac, with git as the exception.** File transfers are `rsync`/`scp` run locally against `hpc:`, and Spartan's nodes do not `ssh` or `scp` out to other hosts. Every git command is available on Spartan, network ones included (`clone`, `fetch`, `pull`, `push`, submodules, and `uv sync` resolving git dependencies). Prefer an HTTPS remote where it works; use SSH remotes where it does not, as with private repositories pulled in as `uv` dependencies. For git over SSH, forward the Mac's agent (`ssh -A -o BatchMode=yes hpc '<git command>'`) so the Mac's key is the one used; any private key kept on Spartan carries a passphrase.
7. **Network services are the exception.** No listening ports on login nodes, no always-on web apps, no third party connecting to a compute node. A job that must open a port checks it is free (`/apps/examples/TCP_Ports`), avoids ports below 1024, 8080 and 8888, and puts a password on it. Jupyter and RStudio go through Open OnDemand.
8. **Spartan holds active data only.** See [`reference/data.md`](reference/data.md) for where each kind of file lives.

If a request can only be met by breaking a rule, say which rule and offer the nearest compliant route.

## Workflow

0. **Adopt the repo's conventions.** Read its existing `.slurm` files, launcher scripts and HPC notes in README/CLAUDE.md, and work through them (same `--account`, log paths, launcher) before writing anything new. Done when you can name the repo's submit path, or have confirmed it has none.
1. **Discover** the live state in one call: `hostname`, `sacctmgr -nP show assoc user=$USER format=account,partition,qos`, `sinfo -s`, `check_project_usage`, `check_home_usage`. Done when user, project, reachable partitions and free quota are read from Spartan. Live output overrides every table in this skill.
2. **Size the request from evidence.** Cores the program will actually keep busy, memory, GPUs, wall time. Use past runs of the same job (`seff <jobid>`, `sacct`) when they exist; otherwise submit a small trial first. Done when each number has a stated source. See [Sizing](#sizing).
3. **Choose the partition** from [Limits](#limits), checking load with `sinfo -O cpusstate -p <partition>`. Done when the request fits the partition's wall time, per-user quota and a single node type.
4. **Write the script** from a file in [`templates/`](templates/) ([index](reference/templates.md)). Software lines come from [`reference/software.md`](reference/software.md). Done when every `#SBATCH` line sits above the first command and `--partition`, `--time`, `--cpus-per-task` or `--ntasks`, `--mem` and `--output` are all explicit.
5. **Validate.** `bash -n script`, then `ssh -o BatchMode=yes hpc 'cd <remote repo> && sbatch --test-only <script>'`, which asks the scheduler for a verdict and start estimate without queuing. Done when both pass and the log directory named in `--output` exists on Spartan.
6. **Submit** through the repo's launcher where one covers the job (no confirmation needed, per rule 2); otherwise after the user confirms the exact `sbatch` line. Use `--parsable` and report the job ID.
7. **Monitor** with `squeue --me` and, once running for a minute, `my-job-stats -j <id> -a`. Explain any pending reason using [`reference/troubleshooting.md`](reference/troubleshooting.md). Within the first check of a running job, confirm that the requested cores or GPUs are busy; cancel-and-fix beats letting an idle allocation run.
8. **Close out.** Report state, elapsed vs requested time, CPU and memory efficiency (`seff <id>`), and the corrected request for next time. Done when the user has those five things and knows where the output is.

## Sizing

- **Defaults when a directive is missing:** 10 minutes, partition `sapphire`, 1 task, 1 CPU, 1 node, 4000 MB per core. Treat a missing `--time` as a bug.
- **Threads:** Spartan sets `OMP_NUM_THREADS=1`. A job asking for N cores exports `OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK` (and whatever its libraries read: `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, a `--jobs` flag) or the extra cores sit idle.
- **Shared-memory work** is `--nodes=1 --ntasks=1 --cpus-per-task=N`. Only MPI programs take `--ntasks > 1` or more than one node; without `--nodes=1` Slurm may spread a non-MPI job across nodes it cannot use.
- **Memory:** `--mem` is per node, `--mem-per-cpu` per core. `Killed` in a log means the request was exceeded.
- **Wall time:** measured runtime plus a margin of about 25%. Short, accurate requests start sooner through backfill; a job whose time limit crosses a maintenance window waits until after it.
- **Priority is fairshare:** it falls with everything the project consumed in the last 14 days, idle allocated cores included. Right-sizing is how the next job starts sooner.
- **GPUs** need evidence that the code uses them and runs faster than on CPU. Ask for the CPU and memory share that goes with each GPU (a quarter of the node).

## Limits

Public partitions, per user (the per-project cap is the same unless noted).
Checked against the wiki and `sacctmgr show qos` on 2026-12-08; news of changes appears in the [change log](https://rcs-knowledge-hub.atlassian.net/wiki/spaces/KB/pages/957415436/Spartan+change+log).

| Partition | Max wall | Queued jobs | CPUs | Memory (MB) | GPUs | Node: cores / MB / GPUs |
|---|---|---|---|---|---|---|
| `sapphire` (default) | 30 d | 15000 | 1400 | 14486111 | | 128 / 976990 (some 2001000) |
| `cascade` | 30 d | shared with sapphire | shared | shared | | 72 / 710000 |
| `interactive` | 2 d | 3 (1 running) | 8 | 73728 | | 128 / 977000 |
| `long` | 90 d | 200 | 36 | 372500 | | 128 / 976990 |
| `bigmem` | 21 d | 200 | 384 | 12382848 | | 72 / 2970000 or 128 / 4060000 |
| `gpu-a100-short` | 4 h | 200 | 16 | 247500 | 2 (1 per job) | 32 / 479910 / 4 × A100 80 GB |
| `gpu-a100` | 7 d | 200 | 384 | 5940000 | 48 | 32 / 479910 / 4 × A100 80 GB |
| `gpu-h100` | 7 d | 200 | 192 | 2850000 | 12 (project 48) | 64 / 950000 / 4 × H100 80 GB |
| `gpu-l40s` | 7 d | 200 | 192 | 2850000 | 12 (project 48) | 64 / 950000 / 4 × L40S 48 GB |

- **GPU jobs over 48 hours:** at most 2 running per user across the public GPU partitions. Jobs of 48 h or less have no such cap, so split or checkpoint long training to stay under it.
- **Choosing:** `sapphire` for nearly all CPU work (newest and largest); `cascade` only when sapphire is saturated; `bigmem` when one node needs more than about 950 GB; `long` only for runs that cannot checkpoint within 30 days; `interactive` for short trials that should start at once.
- Private partitions, their QoS, and partitions that `sinfo` lists but the wiki does not describe: [`reference/partitions.md`](reference/partitions.md).

## Reference

- [`reference/templates.md`](reference/templates.md): which template for which job, plus dependency chains and interactive sessions.
- [`reference/software.md`](reference/software.md): modules and toolchains, Python venv and `uv`, conda, Apptainer, checkpointing.
- [`reference/data.md`](reference/data.md): storage tiers, quotas, staging to node-local `/tmp`, transfers, archiving.
- [`reference/troubleshooting.md`](reference/troubleshooting.md): pending reasons, failures, reading `my-job-stats`, low priority.
- [`reference/partitions.md`](reference/partitions.md): node types, constraints, private partitions.
- [`reference/audit.md`](reference/audit.md): the audit entry point.
- `python3 scripts/fetch_wiki.py --all`: prints the current Spartan wiki as text, for refreshing this skill when the change log has a new entry.

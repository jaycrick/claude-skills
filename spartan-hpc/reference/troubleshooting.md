# Troubleshooting

## A job is pending

`squeue --me` shows the reason in the last column; `squeue --me --start` adds the scheduler's start estimate.
The estimate comes from the backfill plan, which assumes every running and higher-priority job uses its full `--time`; most finish early, so jobs usually start well before it. It is not a deadline either: a higher-priority job submitted later can push the start back. The backfill pass examines only 10 jobs per user per partition (`bf_max_job_user_part=10`), so the rest show `N/A`. Report the estimate to the user as a pessimistic guess, never as a promise.

| Reason | Meaning | What helps |
|---|---|---|
| `Priority` | Higher-priority jobs are ahead | Wait; a shorter `--time` and smaller request backfill sooner |
| `Resources` | Next in line, waiting for nodes to free up | Wait, or try a less loaded partition |
| `QOSMaxCpuPerUserLimit`, `QOSMaxMemPerUserLimit` | The user's running jobs fill the per-user CPU or memory quota for that partition | Starts as the user's other jobs end |
| `MaxCpuPerAccount`, `MaxMemoryPerAccount`, `MaxGRESPerAccount` | The whole project's running jobs fill its CPU, memory or GPU quota, other members included | Starts as project jobs end |
| `QOSMaxJobsPerUserLimit` on a GPU job over 48 h | Two `publicgpu-long` jobs are already running | Resubmit with `--time` of 48 h or less plus checkpointing (tiers in [`../SKILL.md`](../SKILL.md#limits)) |
| `ReqNodeNotAvail, UnavailableNodes:...` | The requested time runs into a maintenance window | Shorten `--time` to finish before it, or wait until after |
| `DependencyNeverSatisfied` | A parent job failed | `scancel` it (with the user's yes), fix the parent, resubmit the chain |
| `PartitionTimeLimit`, `QOSMaxWallDurationPerJobLimit` | `--time` exceeds the partition maximum | Lower `--time` or change partition |
| `AssocGrp...`, `InvalidAccount`, `InvalidQOS` | Wrong `--account`, or a partition or QoS the project cannot use | Check `sacctmgr -nP show assoc user=$USER format=account,partition,qos` |

Why priority is low: `sprio -j <id>` breaks it into age, fairshare, job size, partition and QoS.
On Spartan fairshare dominates: the project's usage, which halves every 30 days.
`sshare -U` shows the current fairshare standing.
The cluster is usually fully allocated, so some queueing is normal; the daily weather report and wait-time pages on the wiki show typical waits.

## A job failed or was killed

Start with `sacct -j <id> -o JobID%20,JobName%24,State,ExitCode,Elapsed,Timelimit,ReqMem,MaxRSS,NodeList` and the tail of its log.

| Sign | Cause | Fix |
|---|---|---|
| State `OUT_OF_MEMORY`, or `Killed` in the log | Memory request exceeded | Raise `--mem` to peak `MaxRSS` plus about 20% |
| State `TIMEOUT` | Hit `--time` | Raise it from measured progress, or checkpoint and chain |
| State `FAILED` within seconds, no log file | `--output` directory missing, or submitted from the wrong directory | Create the directory; submit from the repo root |
| `Lmod has detected the following error ... cannot be loaded as requested` | Module loaded without its toolchain, or wrong case | `module spider <name>` and load the toolchain first |
| `command not found` for the user's own tool | Batch shell lacks the login `PATH` | Use the full path or load it explicitly in the script |
| NaN losses on A100 | cuDNN older than 8 | Use cuDNN 8 or later |
| Random crashes on H100 | Software built with CUDA older than 11.8 | Use a CUDA 11.8+ build |
| `Address already in use` | Another user holds the port | Pick a free port at run time: `. /apps/resplat/helpers/spartan_helpers; PORT=$(find_port 35000 36000)` (`/apps/examples/TCP_Ports`) |
| A poll loop never ends, or ends early | A pipe into `grep -c` or `wc -l` reads a failed `squeue` or ssh as a count | Use [`../scripts/wait_jobs.sh`](../scripts/wait_jobs.sh), which tells a lost connection from a failed `squeue` |
| Output appears late or not at all | Buffered stdout | `stdbuf -o0 -e0 <command>`, or `python -u` |
| Cannot write under `/var/local/tmp` | That path is closed | Write to `/tmp` |

## Is a running job using what it asked for

```bash
my-job-stats -j <id> -a     # per-CPU and per-GPU use since the job started
my-job-stats -j <id> -c     # the last 30 seconds
```

Metrics are sampled every 15 seconds, so give a new job a minute.
For an array task use the `<array>_<index>` form.

| Pattern in the output | Diagnosis | Fix |
|---|---|---|
| One CPU near 100%, the rest near 0 | The program is single-threaded or was not told its thread count | Set the thread variables or the program's own flag; otherwise request 1 core |
| Busy CPUs on the first node, idle on the others | A non-MPI program was given several nodes | `--nodes=1` |
| All CPUs busy but mostly `SYS` or `WIO` | Thrashing or I/O-bound | Fewer threads; stage data to `/tmp` |
| GPU utilisation near 0 | Code is running on CPU, or the data loader starves the GPU | Check device placement; raise loader workers to the allocated cores |
| Memory used far below requested | Over-request | Lower `--mem` next time |

## After a job

```bash
seff <id>                   # CPU efficiency, memory efficiency, wall time
sacct -j <id> -o JobID%20,State,Elapsed,Timelimit,AllocCPUS,TotalCPU,ReqMem,MaxRSS
```

CPU efficiency is `TotalCPU / (Elapsed × AllocCPUS)`.
`MaxRSS` is reported on the `.batch` step line.
Targets for the next submission: cores such that efficiency is above about 75%, memory at peak plus 20%, time at elapsed plus 25%.
Grafana ("Job Stats" dashboard, Spartan login) has the time series for finished jobs; an array task is looked up by its raw ID from `sacct -j <id> -o jobidraw`.

## Help

Support works through tickets, 9am to 5pm on weekdays; external users email `hpc-support@unimelb.edu.au`.
A good ticket has the job ID, the script, the modules loaded and the exact error.
Self-paced training videos, from Linux basics to GPU programming, are listed on [Getting Training](https://rcs-knowledge-hub.atlassian.net/wiki/spaces/KB/pages/1302233090/Getting+Training).
The login message of the day announces maintenance windows; pass on anything in it that affects the user's jobs.

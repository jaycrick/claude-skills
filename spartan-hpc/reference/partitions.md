# Partitions and node types

`sinfo -s` lists every partition; the account's reachable ones come from `sacctmgr -nP show assoc user=$USER format=account,partition,qos`.
Quotas for the public partitions are in the Limits table of [`../SKILL.md`](../SKILL.md).

## Public partitions

| Partition | Nodes | Cores | Memory per node (MB) | CPU | Feature tags |
|---|---|---|---|---|---|
| `sapphire` | 76 | 128 | 976990 | Xeon Gold 6448H | `sr`, `avx512` |
| `sapphire` | 26 | 128 | 2001000 | Xeon Gold 6448H | `sr`, `avx512` |
| `cascade` | 11 | 72 | 710000 | Xeon Gold 6254 | `physg5`, `avx512` |
| `cascade` | 2 | 72 | 1492048 | Xeon Gold 6254 | `physg5`, `avx512` |
| `interactive` | 4 | 128 | 977000 | Xeon Gold 6448H | `sr`, `avx512` |
| `long` | 2 | 128 | 976990 | Xeon Gold 6448H | `sr`, `avx512` |
| `bigmem` | 9 | 72 | 2970000 | Xeon Gold 6254 | `physg5`, `avx512` |
| `bigmem` | 6 | 128 | 4060000 | Xeon Gold 6448H | `sr`, `avx512` |
| `gpu-a100` | 25 | 32 | 479910 | Xeon Gold 6326 | 4 × A100 80 GB |
| `gpu-a100-short` | 2 | 32 | 479910 | Xeon Gold 6326 | 4 × A100 80 GB |
| `gpu-a100-mig` | 2 | 32 | 479910 | | 24 × `1g.10gb` and 4 × `1g.20gb` A100 slices |
| `gpu-h100` | 16 | 64 | 950000 | Xeon Platinum 8462Y+ | 4 × H100 80 GB |
| `gpu-l40s` | 10 | 64 | 950000 | Xeon Platinum 8562Y+ | 4 × L40S 48 GB |

- A request must fit one node type: more cores or memory per node than the largest node in the partition can never start.
- `#SBATCH --constraint=<tag>` pins a job to a node type, e.g. `sr` or `physg5`.
- `sapphire` and `cascade` nodes are linked by 50 Gb low-latency networking, which is what multi-node MPI needs.
- GPU requests: `#SBATCH --gres=gpu:N` with no `--qos` line on public partitions.
- `gpu-a100-mig` hands out slices of an A100: `#SBATCH --gres=gpu:1g.10gb:1`. Request one slice per job.
- Relative speed: H100 runs the tested applications 25% to 200% faster than A100. L40S has less GPU memory (48 GB).

## Sapphire or cascade

A job that lists both, `--partition=sapphire,cascade`, starts on whichever partition can run it first. They share one quota, and cascade bills 1 per core and 0.1 per GB against sapphire's 2.91 and 0.537, so cascade spares fairshare unless the code runs about three times slower there.
Spartan sets `EnforcePartLimits=ANY`: a job too large for a cascade node is still accepted and simply waits for sapphire.

List `sapphire` alone when:

- one node needs more than 72 cores or about 700 GB (only two cascade nodes have 1.5 TB);
- the job is multi-node MPI, so every rank runs on the same node type;
- runs are compared for speed, as in benchmarks and scaling studies (or pin with `--constraint=sr`);
- the code was compiled with `-march=native` on a sapphire node or uses AMX or AVX512-FP16, which fails with `Illegal instruction` on the older Xeon 6254. Module builds run on both.

Cascade's cores are older, so `--time` must cover a run there: time one trial on each when the margin matters.

## Private partitions

Open only to projects of the owning group; the association list shows whether the account has them.
Each needs its QoS line.

| Partition | Owner | QoS | Hardware | Max wall |
|---|---|---|---|---|
| `deeplearn` | Computing and Information Systems | `gpgpudeeplearn` | A100 40 GB (`dlg4`), A100 80 GB (`dlg5`), H100 (`dlg6`) | 14 d |
| `feit-gpu-a100` | FEIT | `feit` | 21 nodes, 4 × A100 80 GB | 7 d |
| `fos-gpu-l40s` | Faculty of Science | `fos` | 12 nodes, 4 × L40S 48 GB | 7 d |
| `fos` | Faculty of Science | `fos` | 4 nodes, 128 cores, 2001000 MB | 30 d |

Access is requested through a help ticket.

## Partitions the wiki does not describe

`sinfo` also shows partitions such as `gpu-a100-preempt`, `gpu-l40s-preempt` and test partitions.
Their rules are unpublished.
Preempt partitions charge nothing, and can cancel a job after its first hour when the hardware's owner needs it.
Name one to the user as an option and use it only on their say-so.

## What a job costs

Fairshare is computed from billed usage: the partition's weights times the job's resources, times the QoS usage factor (tiers in [`../SKILL.md`](../SKILL.md)).

| Partition | per CPU | per GB | per GPU |
|---|---|---|---|
| `sapphire` | 2.91 | 0.537 | |
| `cascade` | 1 | 0.1 | |
| `bigmem` | 1 | 0.001 | |
| `long` | 10 | 1 | |
| `interactive` | 50 | 5 | |
| `gpu-a100`, `gpu-a100-mig`, `gpu-l40s` | 1 | 0.125 | 100 |
| `gpu-a100-short` | 1 | 0.125 | 200 |
| `gpu-h100` | 1 | 0.125 | 500 |
| `gpu-a100-preempt`, `gpu-l40s-preempt` | 0 | 0 | 0 |

- `gpu-h100` charges 5 times `gpu-a100` per GPU, so use it only for code that runs much faster there.
- `gpu-a100-short` charges double, so it buys an earlier start, not a cheaper job.
- `interactive` charges the most per core: use it for trials only.

## How busy is it

```bash
sinfo -O cpusstate -p sapphire     # CPUS(A/I/O/T): allocated / idle / other / total
sinfo -s                           # NODES(A/I/O/T) for every partition
squeue --me --start                # scheduler's start estimate: usually late (troubleshooting.md)
```

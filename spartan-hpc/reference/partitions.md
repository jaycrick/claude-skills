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
| `gpu-a100` | 29 | 32 | 479910 | Xeon Gold 6326 | 4 × A100 80 GB |
| `gpu-a100-short` | 2 | 32 | 479910 | Xeon Gold 6326 | 4 × A100 80 GB |
| `gpu-h100` | 16 | 64 | 950000 | Xeon Platinum 8462Y+ | 4 × H100 80 GB |
| `gpu-l40s` | 10 | 64 | 950000 | Xeon Platinum 8562Y+ | 4 × L40S 48 GB |

- A request must fit one node type: more cores or memory per node than the largest node in the partition can never start.
- `#SBATCH --constraint=<tag>` pins a job to a node type, e.g. `sr` or `physg5`.
- `sapphire` and `cascade` nodes are linked by 50 Gb low-latency networking, which is what multi-node MPI needs.
- GPU requests: `#SBATCH --gres=gpu:N` with no `--qos` line on public partitions.
- Relative speed: H100 runs the tested applications 25% to 200% faster than A100. L40S has less GPU memory (48 GB).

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

`sinfo` also shows partitions such as `gpu-a100-preempt`, `gpu-l40s-preempt`, `gpu-a100-mig` and test partitions.
Their rules are unpublished (a preempt partition can cancel a job when the hardware's owner needs it), so name one to the user as an option and use it only on their say-so.

## How busy is it

```bash
sinfo -O cpusstate -p sapphire     # CPUS(A/I/O/T): allocated / idle / other / total
sinfo -s                           # NODES(A/I/O/T) for every partition
squeue --me --start                # scheduler's start estimate for pending jobs
```

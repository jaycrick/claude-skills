#!/bin/bash
# Many independent runs of one script. Each array task gets the resources below, on sapphire or cascade, whichever is free.
# %4 runs at most four tasks at once: use it when tasks share a licence, a file or heavy I/O.
# Replace NAME, PROJECT, the ITEMS list and the command; submit from the repo root with logs/ present.
#SBATCH --job-name=NAME
#SBATCH --account=PROJECT
#SBATCH --partition=sapphire,cascade
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=0-01:00:00
#SBATCH --array=0-9%4
#SBATCH --output=logs/%x-%A_%a.log

set -euo pipefail
trap 'my-job-stats -a -n -s || true' EXIT
cd "$SLURM_SUBMIT_DIR"

# One entry per array index; keep --array in step with the list length.
ITEMS=(a b c d e f g h i j)
ITEM="${ITEMS[$SLURM_ARRAY_TASK_ID]}"

export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"

module purge
module load foss/2022a Python/3.10.4

# Each task writes its own output file; tasks run concurrently on shared storage.
python my_script.py --item "$ITEM" --out "results/${ITEM}.json"

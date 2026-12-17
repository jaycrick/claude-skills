#!/bin/bash
# One node, one process, many threads or worker processes.
# Runs on sapphire or cascade, whichever starts first: keep within 72 cores and about 700 GB, and size --time for cascade's older cores.
# Replace NAME, PROJECT and the command; submit from the repo root with logs/ present.
#SBATCH --job-name=NAME
#SBATCH --account=PROJECT
#SBATCH --partition=sapphire,cascade
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=0-04:00:00
#SBATCH --output=logs/%x-%j.log

set -euo pipefail
trap 'my-job-stats -a -n -s || true' EXIT   # usage report, also when the command fails
cd "$SLURM_SUBMIT_DIR"

# Spartan defaults OMP_NUM_THREADS to 1; hand the allocation to the libraries.
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export MKL_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OPENBLAS_NUM_THREADS="$SLURM_CPUS_PER_TASK"

module purge
module load foss/2022a Python/3.10.4

python my_script.py --jobs "$SLURM_CPUS_PER_TASK"

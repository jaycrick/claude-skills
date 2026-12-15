#!/bin/bash
# One GPU with its share of the node (a quarter: 8 cores and about 120 GB on gpu-a100).
# --time picks the QoS tier (4 h, 24 h, 48 h, longer); keep it as short as the runtime allows and at 48 h or less where possible.
# gpu-h100 and gpu-l40s nodes have 64 cores and 950 GB, so the per-GPU share there is 16 cores.
# H100 needs software built with CUDA 11.8 or later; A100 needs cuDNN 8 or later.
# Replace NAME, PROJECT and the command; submit from the repo root with logs/ present.
#SBATCH --job-name=NAME
#SBATCH --account=PROJECT
#SBATCH --partition=gpu-a100
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=1-00:00:00
#SBATCH --output=logs/%x-%j.log

set -euo pipefail
trap 'my-job-stats -a -n -s || true' EXIT   # reports GPU utilisation too
cd "$SLURM_SUBMIT_DIR"

export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"

module purge
module load foss/2022a CUDA/12.4.1 cuDNN/9.6.0.74-CUDA-12.4.1

nvidia-smi   # records which GPU the job received

python train.py --workers "$SLURM_CPUS_PER_TASK"

#!/bin/bash
# MPI program across nodes: one task per rank, launched with srun.
# sapphire nodes have 128 cores; whole-node multiples pack best. Stays on sapphire alone so every rank runs on the same node type.
# Replace NAME, PROJECT and the program; submit from the repo root with logs/ present.
#SBATCH --job-name=NAME
#SBATCH --account=PROJECT
#SBATCH --partition=sapphire
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=64
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=4G
#SBATCH --time=0-04:00:00
#SBATCH --output=logs/%x-%j.log

set -euo pipefail
trap 'my-job-stats -a -n -s || true' EXIT
cd "$SLURM_SUBMIT_DIR"

export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"

module purge
module load foss/2022a   # GCC, OpenMPI, FlexiBLAS, FFTW, ScaLAPACK

srun ./my_mpi_program input.dat

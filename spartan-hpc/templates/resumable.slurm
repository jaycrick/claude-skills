#!/bin/bash
# A job split into pieces: the program saves its state when it receives USR1 five minutes before the time limit and exits with code 99; the script then resubmits itself.
# The program must handle USR1 (the default action is to die), write its checkpoint to a temporary file and rename it, resume from the checkpoint when one exists, and exit 0 when finished.
# Any exit code other than 0 and 99 ends the chain with that code. After MAX_RESUBMITS resubmissions the chain stops with an error.
# --signal has no B: prefix, so the signal reaches the program run by srun and not only this shell.
# Replace NAME, SCRIPT and the command; submit from the repo root with logs/ present.
# Resubmitting the same file keeps the time, partition and other directives. Pieces may land on sapphire or cascade, so the checkpoint must not depend on the CPU.
#SBATCH --job-name=NAME
#SBATCH --partition=sapphire,cascade
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=0-08:00:00
#SBATCH --signal=USR1@300
#SBATCH --output=logs/%x-%j.log

# Inside a job $0 is Slurm's spool copy, so name the script by its path from the submit directory.
SCRIPT=path/to/this_script.slurm
MAX_RESUBMITS=5

set -euo pipefail
trap 'my-job-stats -a -n -s || true' EXIT
cd "$SLURM_SUBMIT_DIR"
[ -f "$SCRIPT" ] || { echo "SCRIPT not found: $SCRIPT; the job could not resubmit itself" >&2; exit 1; }

export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"

module purge
module load foss/2022a Python/3.10.4

# The first submission has no RESUBMITS; resubmissions carry it through --export.
RESUBMITS="${RESUBMITS:-0}"

# "|| rc=$?" keeps set -e from ending the script before the exit code is read.
rc=0
srun --cpus-per-task="$SLURM_CPUS_PER_TASK" python simulate.py --checkpoint checkpoint.pkl || rc=$?

if [ "$rc" -eq 99 ]; then
    if [ "$RESUBMITS" -ge "$MAX_RESUBMITS" ]; then
        echo "Checkpointed again but the cap of $MAX_RESUBMITS resubmissions is reached; stopping." >&2
        exit 1
    fi
    # --account keeps each piece on this job's project; in a repo with scripts/hpc_sbatch, submit through it instead so job e-mail carries over too.
    sbatch --account="$SLURM_JOB_ACCOUNT" --export=ALL,RESUBMITS=$((RESUBMITS + 1)) "$SCRIPT"
    exit 0
fi
exit "$rc"

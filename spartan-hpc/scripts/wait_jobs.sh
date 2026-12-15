#!/bin/bash
# Wait on the Mac until the named Slurm jobs leave the queue, then print their final states.
#   wait_jobs.sh <interval seconds> <job id> [<job id> ...]
# The remote command is a bare squeue, so ssh's status says which thing failed:
# 255 is the connection (retried, 6 in a row at most), any other non-zero is squeue (stop).
# Matching runs on the Mac: grep -c exits 1 on a count of 0, and a remote pipe into wc
# reports 0 jobs when squeue itself fails.
set -u
[ $# -ge 2 ] || { echo "usage: wait_jobs.sh <interval seconds> <job id>..." >&2; exit 2; }
interval=$1; shift
for id in "$@"; do
  [[ $id =~ ^[0-9]+$ ]] || { echo "not a job id: $id" >&2; exit 2; }
done
pattern="^($(IFS='|'; echo "$*"))\$"
ids=$(IFS=,; echo "$*")
remote() { ssh -o BatchMode=yes -o ConnectTimeout=30 hpc "$1"; }

failures=0
while :; do
  queue=$(remote 'squeue --me -h -o %F'); rc=$?     # %F: job id, or the array's base id
  if [ "$rc" -eq 255 ]; then
    failures=$((failures + 1))
    [ "$failures" -lt 6 ] || { echo "connection failed 6 times in a row; job state unknown" >&2; exit 255; }
  elif [ "$rc" -ne 0 ]; then
    echo "squeue failed on Spartan (exit $rc); job state unknown" >&2; exit "$rc"
  else
    failures=0
    grep -qE "$pattern" <<<"$queue" || break
  fi
  sleep "$interval"
done
remote "sacct -j $ids -X -n -P -o JobID,JobName,State,ExitCode,Elapsed,Timelimit"

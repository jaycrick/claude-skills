# Account and job e-mail: `hpc.env` and `scripts/hpc_sbatch`

A repo keeps the Slurm account and the job e-mail address out of its committed scripts.
They live in `hpc.env` at the repo root, which is gitignored, and every submission goes through the wrapper `scripts/hpc_sbatch`, which reads it.
Job scripts carry no `--account`, `--mail-user` or `--mail-type` line.

## What goes in `hpc.env`

Only identity and allocation settings:

| Variable | Becomes | Default |
|---|---|---|
| `SBATCH_ACCOUNT` | `--account` (sbatch reads the variable itself) | required; the wrapper stops when it is empty |
| `HPC_MAIL_USER` | `--mail-user`, added by the wrapper | empty: no job e-mail |
| `HPC_MAIL_TYPE` | `--mail-type`, added by the wrapper | `FAIL` when `HPC_MAIL_USER` is set |

Resources (partition, time, memory, cores, QoS) stay in the job scripts.
sbatch's precedence is command-line options, then `SBATCH_*` input environment variables, then `#SBATCH` lines, so an `SBATCH_PARTITION` or `SBATCH_TIMELIMIT` in `hpc.env` would silently override every job script in the repo.
Spartan's Slurm (26.05) has `SBATCH_ACCOUNT` but no input variable for `--mail-user` or `--mail-type`, which is why the wrapper turns the `HPC_MAIL_*` values into options.

**Adding a setting:** another private or machine-specific value goes into `hpc.env` as an `HPC_*` variable, and the wrapper turns it into an sbatch option, as it does for e-mail.
An `SBATCH_*` variable is used directly only for identity or allocation.
Options and input variables are listed on the [sbatch man page](https://slurm.schedmd.com/sbatch.html); check the installed version with `sbatch --version` before relying on one.

## Setting up a repo

1. Copy [`../templates/hpc_sbatch`](../templates/hpc_sbatch) to `scripts/hpc_sbatch`, keeping it executable (`chmod 755`). It runs under macOS bash 3.2 and Spartan's bash 5.
2. Copy [`../templates/hpc.env.example`](../templates/hpc.env.example) to the repo root as `hpc.env.example`, committed with `SBATCH_ACCOUNT=` left empty.
3. Add to `.gitignore`:
   ```
   # Machine-specific Slurm settings (account, job e-mail); see hpc.env.example.
   hpc.env
   ```
4. Delete `#SBATCH --account`, `--mail-user` and `--mail-type` lines from the job scripts, and replace `sbatch` with `scripts/hpc_sbatch` in every launcher. Options such as `--parsable`, `--dependency` and `--array` pass straight through, so `id=$(scripts/hpc_sbatch --parsable scripts/fit.slurm)` works unchanged. A self-resubmitting job (as in `resumable.slurm`) resubmits through `scripts/hpc_sbatch` too.
5. On Spartan, in the repo's checkout, create `hpc.env` from the example and fill in the account from `sacctmgr -nP show assoc user=$USER format=account` (and the e-mail, if the user wants job mail). It is created on the machine that submits and never synced from the Mac. Like any file written on Spartan, it waits for the user's yes (house rule 2), and the values come from the user.
6. Mention the setup in the repo's README or HPC notes: copy `hpc.env.example` to `hpc.env`, fill it in, submit with `scripts/hpc_sbatch`.

Done when `git grep -nE -- '--account|--mail-user' -- '*.slurm' '*.sh'` finds nothing outside the wrapper, `git check-ignore hpc.env` succeeds, and the validation below passes.

## Validating

`ssh -o BatchMode=yes hpc 'cd <remote repo> && scripts/hpc_sbatch --test-only scripts/<job>.slurm'` loads `hpc.env` and asks the scheduler for a verdict without queuing.
A wrong account fails there with `Invalid account or account/partition combination specified`.
A submission without `--test-only` asks first, like `sbatch` (house rule 2).
`HPC_ENV=/path/to/file` points the wrapper at another settings file, such as a second project's account.

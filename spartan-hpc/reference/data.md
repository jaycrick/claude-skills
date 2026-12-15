# Data on Spartan

Spartan is for data under active computation.
Finished or idle data is archived elsewhere (Mediaflux or the RCS S3 service) and removed.

## Where files live

| Location | Size | Backed up | Speed | Use for |
|---|---|---|---|---|
| `/home/<user>` | 50 GB | yes | slowest | dotfiles, small personal files |
| `/data/gpfs/projects/<project>` | 500 GB default, raised by ticket in steps up to 10 TB | nightly, no snapshots | fast | code checkouts, environments, inputs, results |
| `/data/scratch/projects/<project>` | on request | no | faster (NVMe) | temporary job data; files older than about 90 days may be deleted |
| `/tmp` inside a job | up to 1.8 TB per node, shared between its jobs | no, wiped when the job ends | fastest | heavy I/O during one job |

- Usage: `check_project_usage` and `check_home_usage`. Both report a file-count quota beside the size quota; environments and caches (tens of thousands of small files each) are what exhaust it, so remove stale ones and keep many-small-file outputs in archives.
- There is no undelete and no snapshot: a removed file is gone. List what a delete or overwrite would touch and get the user's yes first.
- All three network filesystems are visible from every node at once. Concurrent jobs each write their own files.
- Project files are shared through group permissions; the owner grants them with `chmod g+rX`.
- Quota increases and a scratch directory are requested by help ticket, for present need rather than a lifetime maximum.

## Staging to node-local `/tmp`

For jobs with many small reads or writes, copy in, work locally, copy out:

```bash
#SBATCH --tmp=50G        # steers the job to a node with that much free local disk

cp -r /data/gpfs/projects/PROJECT/input /tmp/input
my_program --in /tmp/input --out /tmp/results
cp -r /tmp/results /data/gpfs/projects/PROJECT/run42/   # before the script ends
```

`/tmp` is private to the job on each node and is emptied when the job finishes, so the copy-out belongs in the script (in the `EXIT` trap if results matter after a failure).

## Transfers

Run on the Mac; Spartan cannot reach the Mac.

```bash
rsync -avzP local_dir/ hpc:/data/gpfs/projects/PROJECT/dir/            # push
rsync -avzP hpc:/data/gpfs/projects/PROJECT/run42/results/ results/    # pull
rsync -avzPn --delete src/ hpc:/path/dst/                              # -n previews what --delete would remove
```

- `--update` keeps files that are newer at the destination.
- `--delete` makes the destination mirror the source: always preview with `-n` and show the user the list.
- Exclude what should not travel (`.venv`, caches, `.git` when syncing a working tree).
- Code moves with git on Spartan (HTTPS remote preferred, SSH remote where HTTPS does not work, see house rule 6) or with rsync from the Mac. Results can be committed and pushed from the Spartan checkout.
- Data that lives on another server: log in there and push to Spartan from that side.

## Archiving to Mediaflux

The `unimelb-mf-clients` module is the permitted client, including on login nodes.

```bash
module purge
module load unimelb-mf-clients/current
unimelb-mf-upload --mf.config ~/.Arcitecta/mflux.cfg --nb-workers 4 --dest /projects/<name> <files>
unimelb-mf-download --mf.config ~/.Arcitecta/mflux.cfg --nb-workers 4 --out <dir> <path>
# after an upload: lists missing or differing files, compared by name, size and checksum
unimelb-mf-check --mf.config ~/.Arcitecta/mflux.cfg --direction up --output check.csv <dir> /projects/<name>/<dir>
```

- The secure token lives only in `~/.Arcitecta/mflux.cfg`, readable by the user alone (`chmod 600`). It never appears on a command line, in a script or in the repo.
- Run large transfers as a job (`sbatch` needs the user's yes, rule 2).
- Do not copy the `sshpass -p '<TOKEN>' rsync -e ssh` form in `/apps/examples/Mediaflux`: it exposes the token and uses `ssh` out of Spartan (house rule 6).
- Removing the Spartan copy after an upload is a delete. First run `unimelb-mf-check` and see that it lists no missing or differing file, then list what would be removed and ask for the user's yes.
- For the RCS S3 service, `module load rclone/1.73.0`.

## Shared datasets

Under `/data/gpfs/datasets/` and `/data/scratch/datasets/` (ImageNet, AlphaFold, Kraken, GTDB-Tk, ColabFold, HCP Connectome, ObjectNet), after joining the Software group in the Research Computing Portal.
Use these copies rather than downloading another.

## Sensitive data

Classify research data with the University's Research Data Classification Tool before placing it on Spartan; ports opened by a job are reachable by every other user.

## Account lifecycle

An account whose email bounces is locked, and its home directory is deleted 6 months later.
A project with no unlocked members is expired, and its project and scratch data are deleted 6 months after that.

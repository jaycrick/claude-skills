# Software on Spartan

Spartan runs Red Hat Enterprise Linux 9.
Software comes from the module system, from environments in the user's own storage, or from an Apptainer container.
Anything needing root is requested from HPC support, who install it as a module.

## Tools over ssh

A one-off `ssh hpc '<command>'` starts a non-login shell.
`module` and the Slurm commands work in it; tools installed in the user's own `PATH` (such as `uv` in `~/.local/bin`) need a login shell: `ssh -o BatchMode=yes hpc 'bash -lc "cd <repo> && uv sync"'`.

## Modules

- Names are case-sensitive, and a module is visible only after its toolchain is loaded: `module load foss/2022a Python/3.10.4`, never `Python/3.10.4` alone.
- `module spider <name>` searches everything and says which toolchain to load first; `module avail` lists what the loaded toolchain exposes; `module_list_toolchains` lists toolchains.
- Job scripts begin with `module purge` so the job does not inherit the submitting shell's modules, and load everything from a single toolchain.
- Modules are loaded inside the job script rather than on the login node.

| Toolchain | Contains |
|---|---|
| `GCCcore`, `GCC` | compilers (and binutils) |
| `gompi` | GCC + OpenMPI |
| `foss` | gompi + FlexiBLAS, FFTW, ScaLAPACK (default `foss/2022a`) |
| `intel-compilers`, `iompi`, `iomkl` | Intel compilers, + OpenMPI, + MKL |
| `NVHPC` | NVIDIA HPC compilers |

| Task | Load |
|---|---|
| Scientific Python (numpy, scipy, pandas, mpi4py) | `foss/2022a Python/3.10.4 SciPy-bundle/2022.05` |
| R | `foss/2022a R/4.2.1` |
| TensorFlow on GPU | `foss/2022a Python/3.10.4 TensorFlow/2.11.0-CUDA-11.7.0` |
| Other GPU code | `foss/2022a CUDA/12.4.1 UCX-CUDA/1.16.0-CUDA-12.4.1 cuDNN/9.6.0.74-CUDA-12.4.1` |
| Containers | `Apptainer` |

Versions move; confirm with `module spider` before writing them into a script.
The installed GPU driver supports CUDA up to 13.2.
Structural biology tools: `source /programs/sbgrid.shrc`.

## Python

Pick one of these per job and keep to it.

**Module Python + virtualenv.** Create once on the login node, activate in the job:

```bash
module load GCCcore/11.3.0 Python/3.10.4
virtualenv /data/gpfs/projects/PROJECT/venvs/myenv
source /data/gpfs/projects/PROJECT/venvs/myenv/bin/activate
pip install <packages>
```

In the job: the same `module load` line, then `source .../bin/activate`.
Keep one Python version across module and venv.

**uv.** A project with `uv.lock` syncs once before submission (`uv sync`, on the login node); job scripts then call `uv run --no-sync python ...`.
Running `uv sync` inside array tasks makes them race on one `.venv`.

**Conda.**

```bash
module load Anaconda3/2024.02-1
eval "$(conda shell.bash hook)"
conda activate myenv
```

- `conda init` is never run; it rewrites `.bashrc` and shadows system libraries.
- A job using a conda environment loads no other software modules: everything it needs is installed in the environment.
- Environments go to project storage: `export CONDA_ENVS_PATH=/data/gpfs/projects/PROJECT/anaconda3/envs` and `CONDA_PKGS_DIRS=.../pkgs` in `~/.bash_profile`.

Environments and caches (`.venv`, `~/.cache/uv`, `~/.cache/pip`, conda `pkgs`) fill the 50 GB home quickly; point them at the project directory (`UV_CACHE_DIR`, `PIP_CACHE_DIR`, the conda variables above).

## R

`module load foss/2022a R/4.2.1`; packages install to `~/R` with `install.packages()` on the login node.

## Compiling

Compile the user's own code inside a job or interactive session with a loaded toolchain.
Third-party packages are requested as modules, which gets them built with the right flags and licences.

## Containers

Docker cannot run on Spartan; Apptainer runs Docker images instead.

```bash
module load Apptainer
export APPTAINER_BINDPATH=/data:/data      # project and scratch are invisible inside otherwise
apptainer exec --nv image.sif python train.py   # --nv exposes the GPUs
```

Images are large: build or pull them into project storage. Example job: `/apps/examples/Apptainer`.

## Checkpointing

A job longer than its partition allows, or longer than 48 h on a GPU, is split into resumable pieces.
Prefer the application's own checkpoint and resume, chained with `--dependency=afterok` or resubmitted as an array with `%1`.
DMTCP checkpoints an unmodified program:

```bash
module load GCCcore/11.3.0 DMTCP/3.0.0
. start_coordinator
start_coordinator -i 3600            # checkpoint every hour
dmtcp_launch -j ./my_program
# to resume, in a new job after the same module and coordinator lines:
./dmtcp_restart_script.sh -h $DMTCP_COORD_HOST -p $DMTCP_COORD_PORT
```

Examples: `/apps/examples/checkpoint`.

## Editors and notebooks

VS Code Remote-SSH attaches through Slurm (`/apps/resplat/bin/vscode-shell-proxy.py` as the `RemoteCommand`) so its processes run on a compute node, with `/data/**` and `/apps/**` excluded from file watching and search.
Jupyter, RStudio, MATLAB and remote desktops run from Open OnDemand.

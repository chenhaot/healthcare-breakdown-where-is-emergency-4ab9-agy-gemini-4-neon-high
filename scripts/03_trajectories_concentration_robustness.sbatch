#!/bin/bash
#SBATCH --job-name=hc_d2_d3_rob
#SBATCH --account=general_group
#SBATCH --partition=general
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:45:00
#SBATCH --output=dsi-slurm-artifacts/%j/slurm_%j.out
#SBATCH --error=dsi-slurm-artifacts/%j/slurm_%j.err

set -euo pipefail
echo "Host: $(hostname)"
echo "PWD: $(pwd)"
echo "Date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "CPUs: ${SLURM_CPUS_PER_TASK:-unknown}"

export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4

.venv/bin/python src/03_trajectories_concentration_robustness.py

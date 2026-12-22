#!/bin/bash
#SBATCH --job-name=hc_figures
#SBATCH --account=general_group
#SBATCH --partition=general
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:15:00
#SBATCH --output=dsi-slurm-artifacts/%j/slurm_%j.out
#SBATCH --error=dsi-slurm-artifacts/%j/slurm_%j.err

set -euo pipefail
echo "Host: $(hostname)"
echo "PWD: $(pwd)"
echo "Date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"

export MPLBACKEND=Agg
.venv/bin/python src/04_generate_figures.py

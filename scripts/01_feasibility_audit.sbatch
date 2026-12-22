#!/bin/bash
#SBATCH --job-name=hc_audit
#SBATCH --account=general_group
#SBATCH --partition=general
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:20:00
#SBATCH --output=dsi-slurm-artifacts/%j/slurm_%j.out
#SBATCH --error=dsi-slurm-artifacts/%j/slurm_%j.err

set -euo pipefail
echo "Host: $(hostname)"
echo "PWD: $(pwd)"
echo "Date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "CPUs: ${SLURM_CPUS_PER_TASK:-unknown}"

.venv/bin/python src/01_feasibility_audit.py

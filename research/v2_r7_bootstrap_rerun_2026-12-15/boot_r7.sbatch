#!/bin/bash
# Corrected-R7 rerun of the 999-replicate paired PIN-cluster bootstrap (same seeds as job 33143959).
# 40 tasks: cohort = task / 20, chunk = task % 20. Submit twice (replicas A and B) on different
# partition sets; outputs must be byte-identical across replicas (determinism check).
# Usage: sbatch --array=0-39 --partition=... boot_r7.sbatch REPLICA
#SBATCH --job-name=v2bootR7
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --requeue
#SBATCH --output=/home/nacevedo/orcd/scratch/v2_r7_rerun_2026-12-15/logs/%x_%A_%a.log
set -euo pipefail
REPLICA=$1
REPO=$HOME/Github/reducing-regressivity-refinements
OR=$HOME/RA/soft-vertical-equity-constrained-mass-appraissal
PM=$HOME/orcd/scratch/regressivity_checks_20261214/private_lineage
S=$HOME/orcd/scratch/v2_r7_rerun_2026-12-15/$REPLICA
COHORTS=(heldout forward_2025)
T=${SLURM_ARRAY_TASK_ID}
export VEI_APPROVED_DIR=$REPO/research/closure_stage2_2026-12-15
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"$HOME/.conda/envs/fairness_env/bin/python3" -I \
  "$REPO/research/v2_r7_bootstrap_rerun_2026-12-15/township_and_bootstrap_r7.py" \
  boot "$OR" "$PM" "$S/boot" "${COHORTS[$((T / 20))]}" $((T % 20)) 20 999

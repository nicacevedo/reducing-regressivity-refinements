#!/bin/bash
# Track P one-origin base fits (18 tasks). Submit ONLY after the protocol JSON is FROZEN with all sign-offs
# (track_p_fit.py refuses otherwise). Required environment variables:
#   ORIG_ROOT   original project checkout          PROTOCOL  frozen protocol JSON
#   ORIGIN      e.g. heldout_primary               PRIV_OUT  private output dir (outside Git)
#   REPO        this repository                    SEED      optional (default: frozen 2025)
# Example:
#   sbatch --export=ALL,ORIG_ROOT=...,PROTOCOL=...,ORIGIN=heldout_primary,PRIV_OUT=...,REPO=... \
#          --output=$PRIV_OUT/logs/%A_%a.out track_p_one_origin.sbatch
#SBATCH --job-name=trackp_fit
#SBATCH --partition=sched_mit_sloan_batch,mit_normal,mit_preemptable
#SBATCH --array=0-17
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --requeue
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "$ORIG_ROOT"
"$HOME/.conda/envs/fairness_env/bin/python3" -I "$REPO/research/closure_stage2_execution_2026-12-15/track_p_fit.py" \
  "$ORIG_ROOT" "$PROTOCOL" "$ORIGIN" "$SLURM_ARRAY_TASK_ID" "$PRIV_OUT/fits" ${SEED:+--seed "$SEED"}

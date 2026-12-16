#!/bin/bash
# Track P stage 1: 22-task array (0 native, 1 custom_zero, 2-9 Direct, 10-17 Surrogate, 18-21 strong Direct).
# Required environment (all mandatory; the script stops if any is unset):
#   ORIG_ROOT  authors' original project        PROTOCOL  protocol_frozen.json (sha256 pinned in code)
#   RUN_ID     immutable run id                 ORIGIN    heldout_primary | forward_2025 | earlier_2022
#   SEED       2025 | 2026 | 2027               PRIV_ROOT private output root (outside Git)
#   CODE_DIR   this folder                      TECHNICAL_SMOKE  1 for <=20-tree smoke (run_id smoke-*), else 0
# Submit (logs under scratch):
#   sbatch --export=ALL,ORIG_ROOT=...,PROTOCOL=...,RUN_ID=...,ORIGIN=...,SEED=...,PRIV_ROOT=...,CODE_DIR=...,TECHNICAL_SMOKE=0 \
#          --output=$PRIV_ROOT/logs/%x_%A_%a.out tp_fit.sbatch
#SBATCH --job-name=tp_fit
#SBATCH --partition=ou_sloan_batch,mit_normal,mit_preemptable
# rocky8 only: sched_mit_sloan_batch is CentOS 7 (bash 4.2, glibc 2.17 libm): excluded for bit reproducibility
#SBATCH --constraint=rocky8
#SBATCH --array=0-21
#SBATCH --cpus-per-task=1
#SBATCH --mem=6G
#SBATCH --time=02:00:00
#SBATCH --requeue
set -euo pipefail
: "${ORIG_ROOT:?ORIG_ROOT is required}"
: "${PROTOCOL:?PROTOCOL is required}"
: "${RUN_ID:?RUN_ID is required}"
: "${ORIGIN:?ORIGIN is required}"
: "${SEED:?SEED is required}"
: "${PRIV_ROOT:?PRIV_ROOT is required}"
: "${CODE_DIR:?CODE_DIR is required}"
: "${TECHNICAL_SMOKE:?TECHNICAL_SMOKE must be 0 or 1}"
: "${SLURM_ARRAY_TASK_ID:?must run as an array task}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
export NPY_DISABLE_CPU_FEATURES="AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"  # cross-node bit reproducibility (see tp_freeze.NUMERIC_ENV)
SMOKE=()
if [[ "$TECHNICAL_SMOKE" == "1" ]]; then SMOKE=(--technical-smoke); elif [[ "$TECHNICAL_SMOKE" != "0" ]]; then echo "TECHNICAL_SMOKE must be 0 or 1" >&2; exit 2; fi
echo "host=$(hostname) job=${SLURM_JOB_ID} array=${SLURM_ARRAY_JOB_ID:-}_${SLURM_ARRAY_TASK_ID} restart=${SLURM_RESTART_COUNT:-0} start=$(date -Is)"
"$HOME/.conda/envs/fairness_env/bin/python3" -I "$CODE_DIR/tp_fit.py" --orig-root "$ORIG_ROOT" --protocol "$PROTOCOL" \
  --run-id "$RUN_ID" --origin "$ORIGIN" --seed "$SEED" --task "$SLURM_ARRAY_TASK_ID" --priv-root "$PRIV_ROOT" ${SMOKE[@]+"${SMOKE[@]}"}
echo "end=$(date -Is)"

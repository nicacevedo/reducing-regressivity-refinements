#!/bin/bash
# Track P stage 2 for one run/origin/seed: candidate bank, V metrics, Analysis A/B, sealed selection artifacts.
# Required environment: ORIG_ROOT PROTOCOL RUN_ID ORIGIN SEED PRIV_ROOT CODE_DIR AGG_OUT TECHNICAL_SMOKE(0|1)
#   AGG_OUT  aggregate output dir (repo: research/track_p_production_2026-12-15/out)
# Submit after the 22 fits: sbatch --dependency=afterok:<fit array id> --export=ALL,... --output=$PRIV_ROOT/logs/%x_%j.out tp_select.sbatch
#SBATCH --job-name=tp_select
#SBATCH --partition=ou_sloan_batch,mit_normal,mit_preemptable
# rocky8 only: sched_mit_sloan_batch is CentOS 7 (bash 4.2, glibc 2.17 libm): excluded for bit reproducibility
#SBATCH --constraint=rocky8
#SBATCH --cpus-per-task=1
#SBATCH --mem=6G
#SBATCH --time=01:00:00
#SBATCH --requeue
set -euo pipefail
: "${ORIG_ROOT:?ORIG_ROOT is required}"
: "${PROTOCOL:?PROTOCOL is required}"
: "${RUN_ID:?RUN_ID is required}"
: "${ORIGIN:?ORIGIN is required}"
: "${SEED:?SEED is required}"
: "${PRIV_ROOT:?PRIV_ROOT is required}"
: "${CODE_DIR:?CODE_DIR is required}"
: "${AGG_OUT:?AGG_OUT is required}"
: "${TECHNICAL_SMOKE:?TECHNICAL_SMOKE must be 0 or 1}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
export NPY_DISABLE_CPU_FEATURES="AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"  # cross-node bit reproducibility (see tp_freeze.NUMERIC_ENV)
SMOKE=()
if [[ "$TECHNICAL_SMOKE" == "1" ]]; then SMOKE=(--technical-smoke); elif [[ "$TECHNICAL_SMOKE" != "0" ]]; then echo "TECHNICAL_SMOKE must be 0 or 1" >&2; exit 2; fi
echo "host=$(hostname) job=${SLURM_JOB_ID} restart=${SLURM_RESTART_COUNT:-0} start=$(date -Is)"
"$HOME/.conda/envs/fairness_env/bin/python3" -I "$CODE_DIR/tp_select.py" --orig-root "$ORIG_ROOT" --protocol "$PROTOCOL" \
  --run-id "$RUN_ID" --origin "$ORIGIN" --seed "$SEED" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" ${SMOKE[@]+"${SMOKE[@]}"}
echo "end=$(date -Is)"

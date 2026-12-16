#!/bin/bash
# Track P stage 3 for one run/origin/seed, one step per submission (EVAL_STEP):
#   prepare  E metrics + bootstrap plan; refuses unless the sealed selection and its aggregate anchor verify
#   boot     array 0-44 (45 = 3 clusters x (5 A + 8 A6 + B1 + optional B1core)): one (contrast, cluster type) paired bootstrap per task, 1 CPU each
#   gather   refuses unless every planned bootstrap output exists exactly once and matches the plan
# Required environment: ORIG_ROOT PROTOCOL RUN_ID ORIGIN SEED PRIV_ROOT CODE_DIR AGG_OUT TECHNICAL_SMOKE(0|1) EVAL_STEP
# Normally submitted by submit_bank.sh (prepare afterok:select; boot --array=0-44 afterok:prepare; gather afterany:boot).
#SBATCH --job-name=tp_evaluate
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
: "${EVAL_STEP:?EVAL_STEP must be prepare, boot or gather}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
export NPY_DISABLE_CPU_FEATURES="AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"  # cross-node bit reproducibility (see tp_freeze.NUMERIC_ENV)
SMOKE=()
if [[ "$TECHNICAL_SMOKE" == "1" ]]; then SMOKE=(--technical-smoke); elif [[ "$TECHNICAL_SMOKE" != "0" ]]; then echo "TECHNICAL_SMOKE must be 0 or 1" >&2; exit 2; fi

case "$EVAL_STEP" in
  prepare|gather) ;;
  boot) : "${SLURM_ARRAY_TASK_ID:?boot must run as an array task}" ;;
  *) echo "EVAL_STEP must be prepare, boot or gather" >&2; exit 2 ;;
esac
echo "host=$(hostname) job=${SLURM_JOB_ID} step=$EVAL_STEP array=${SLURM_ARRAY_JOB_ID:-}_${SLURM_ARRAY_TASK_ID:-} restart=${SLURM_RESTART_COUNT:-0} start=$(date -Is)"
run_step() {
  "$HOME/.conda/envs/fairness_env/bin/python3" -I "$CODE_DIR/tp_evaluate.py" "$EVAL_STEP" --orig-root "$ORIG_ROOT" --protocol "$PROTOCOL" \
    --run-id "$RUN_ID" --origin "$ORIGIN" --seed "$SEED" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" "$@" ${SMOKE[@]+"${SMOKE[@]}"}
}
if [[ "$EVAL_STEP" == boot ]]; then
  # BOOT_BUNDLE plan jobs per array task (default 1): task t runs indices t*K .. t*K+K-1 (QOS submit-limit friendly)
  K=${BOOT_BUNDLE:-1}
  for ((i = SLURM_ARRAY_TASK_ID * K; i < (SLURM_ARRAY_TASK_ID + 1) * K; i++)); do run_step --task-index "$i"; done
else
  run_step
fi
echo "end=$(date -Is)"

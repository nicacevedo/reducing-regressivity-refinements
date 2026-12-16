#!/bin/bash
# v2 extension (S1-S4) job for one origin/seed (or all banks for S3/S4 stages that take no bank).
# Required environment: STAGE (s1_select|s1_evaluate|s3|s4_fit|s4_evaluate) PRIV_ROOT AGG_OUT; ORIGIN SEED for bank stages;
#   ORIG_ROOT for s4_fit/s4_evaluate (date column read by key, no price).
# Submit: sbatch --export=ALL,STAGE=...,ORIGIN=...,SEED=...,PRIV_ROOT=...,AGG_OUT=... --output=$PRIV_ROOT/logs/%x_%j.out ext_job.sbatch
#SBATCH --job-name=v2ext
#SBATCH --partition=ou_sloan_batch,mit_normal,mit_preemptable
#SBATCH --constraint=rocky8
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH --exclude=node2621,node2435
set -euo pipefail
: "${STAGE:?STAGE is required}"
: "${PRIV_ROOT:?PRIV_ROOT is required}"
: "${AGG_OUT:?AGG_OUT is required}"
CODE_DIR=${CODE_DIR:-$HOME/Github/reducing-regressivity-refinements/research/v2_extension_s1_s4_2026-12-15}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
export NPY_DISABLE_CPU_FEATURES="AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"
PY="$HOME/.conda/envs/fairness_env/bin/python3"
echo "host=$(hostname) job=${SLURM_JOB_ID} stage=$STAGE origin=${ORIGIN:-} seed=${SEED:-} start=$(date -Is)"
case "$STAGE" in
  s1_select)   "$PY" -I "$CODE_DIR/s1_select.py" --origin "$ORIGIN" --seed "$SEED" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" ;;
  s1_evaluate) "$PY" -I "$CODE_DIR/s1_evaluate.py" --origin "$ORIGIN" --seed "$SEED" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" ;;
  s3)          "$PY" -I "$CODE_DIR/s3_frontier.py" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" ;;
  s4_fit)      "$PY" -I "$CODE_DIR/s4_trend.py" fit --orig-root "$ORIG_ROOT" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" ;;
  s4_evaluate) "$PY" -I "$CODE_DIR/s4_trend.py" evaluate --orig-root "$ORIG_ROOT" --priv-root "$PRIV_ROOT" --agg-out "$AGG_OUT" ;;
  *) echo "unknown STAGE $STAGE" >&2; exit 2 ;;
esac
echo "end=$(date -Is)"

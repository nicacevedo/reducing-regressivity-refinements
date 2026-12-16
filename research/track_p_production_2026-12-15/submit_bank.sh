#!/bin/bash
# Submit one Track P bank (one run/origin/seed) on the shared cluster (rocky8 nodes only, see the sbatch headers):
#   fit replica A (ou_sloan_batch,mit_normal) + fit replica B (mit_preemptable): 22 tasks each,
#     1 CPU, 6G, identical requests, same output dirs; first writer publishes, the second records a determinism check
#     (never overwrites)
#   -> select (OR dependency afterok:A?afterok:B: starts as soon as EITHER replica array fully succeeds; tp_select
#      itself refuses an incomplete bank; the slower replica keeps running as a hash-verification replica)
#   -> evaluate prepare (afterok) -> bootstrap array (BOOT_BUNDLE plan jobs per task), 1 CPU each (afterok)
#   -> gather (afterany; gather refuses unless every planned job output exists exactly once)
# Usage: submit_bank.sh ORIGIN SEED RUN_ID [fit|all|chain]
#   fit (default) submits the two fit replicas only; all submits fits + the whole chain;
#   chain submits select -> prepare -> boot -> gather without fits (select and prepare are idempotent: an existing
#   sealed selection / prepared E is verified and left unmodified).
#   Substantive 'all'/'chain' additionally require TP_ALLOW_SUBSTANTIVE_EVAL=1 (set only after the lead's code review).
# Environment: TECHNICAL_SMOKE=0|1 (default 0; 1 requires RUN_ID smoke-*), ORIG_ROOT, PRIV_ROOT (defaults below),
#   PART_A / PART_B / PART_EVAL partition lists, REPLICAS=1|2, FIT_ARRAY (default 0-21; e.g. 11-13 to refit missing
#   tasks of a bank whose other tasks are published), BOOT_BUNDLE (default 3), EXCLUDE_NODES (default: nodes observed
#   to run fits >30x slower on 2026-12-15; empty string disables).
set -euo pipefail
[[ $# -ge 3 ]] || { echo "usage: $0 ORIGIN SEED RUN_ID [fit|all|chain]" >&2; exit 2; }
ORIGIN=$1; SEED=$2; RUN_ID=$3; STAGES=${4:-fit}
CODE_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
ORIG_ROOT=${ORIG_ROOT:-$HOME/RA/soft-vertical-equity-constrained-mass-appraissal}
PRIV_ROOT=${PRIV_ROOT:-$HOME/orcd/scratch/track_p_2026-12-15}
TECHNICAL_SMOKE=${TECHNICAL_SMOKE:-0}
PROTOCOL=$CODE_DIR/protocol_frozen.json
AGG_OUT=$CODE_DIR/out
case "$STAGES" in fit|all|chain) ;; *) echo "stages must be fit, all or chain" >&2; exit 2 ;; esac
if [[ "$STAGES" != fit && "$TECHNICAL_SMOKE" != 1 && "${TP_ALLOW_SUBSTANTIVE_EVAL:-0}" != 1 ]]; then
  echo "substantive select/evaluate requires TP_ALLOW_SUBSTANTIVE_EVAL=1 (after lead review)" >&2; exit 2
fi
LOG=$PRIV_ROOT/logs/run=$RUN_ID/origin=$ORIGIN/seed=$SEED
mkdir -p "$LOG"
EXP="ALL,ORIG_ROOT=$ORIG_ROOT,PROTOCOL=$PROTOCOL,RUN_ID=$RUN_ID,ORIGIN=$ORIGIN,SEED=$SEED,PRIV_ROOT=$PRIV_ROOT,CODE_DIR=$CODE_DIR,AGG_OUT=$AGG_OUT,TECHNICAL_SMOKE=$TECHNICAL_SMOKE"
EXCL=${EXCLUDE_NODES-node2621,node2435}
sb() { sbatch --parsable --constraint=rocky8 ${EXCL:+--exclude=$EXCL} "$@"; }
PA=${PART_A:-ou_sloan_batch,mit_normal}; PB=${PART_B:-mit_preemptable}
PEVAL=${PART_EVAL:+--partition=$PART_EVAL}
DEP=
if [[ "$STAGES" != chain ]]; then
  FA=${FIT_ARRAY:-0-21}
  A=$(sb --job-name=tp_fit_A --array=$FA --partition=$PA --export="$EXP" --output="$LOG/%x_%A_%a.out" "$CODE_DIR/tp_fit.sbatch")
  if [[ "${REPLICAS:-2}" == 2 ]]; then
    B=$(sb --job-name=tp_fit_B --array=$FA --partition=$PB --export="$EXP" --output="$LOG/%x_%A_%a.out" "$CODE_DIR/tp_fit.sbatch"); DEP="--dependency=afterok:$A?afterok:$B"
  else B=none; DEP="--dependency=afterok:$A"; fi
  echo "run=$RUN_ID origin=$ORIGIN seed=$SEED smoke=$TECHNICAL_SMOKE fit_array=$FA fit_A=$A fit_B=$B"
fi
if [[ "$STAGES" != fit ]]; then
  S=$(sb $DEP --job-name=tp_select $PEVAL --export="$EXP" --output="$LOG/%x_%j.out" "$CODE_DIR/tp_select.sbatch")
  P=$(sb --dependency=afterok:$S --job-name=tp_eval_prepare $PEVAL --export="$EXP,EVAL_STEP=prepare" --output="$LOG/%x_%j.out" "$CODE_DIR/tp_evaluate.sbatch")
  # 45 = 3 cluster types x (5 A + 8 A6 + B1 + optional B1core); indices beyond the actual plan exit 0
  K=${BOOT_BUNDLE:-3}; NT=$(( (45 + K - 1) / K - 1 ))   # bundle K plan jobs per task (QOS per-user submit limits)
  BT=$(sb --dependency=afterok:$P --job-name=tp_eval_boot --array=0-$NT --mem=2G $PEVAL --export="$EXP,EVAL_STEP=boot,BOOT_BUNDLE=$K" --output="$LOG/%x_%A_%a.out" "$CODE_DIR/tp_evaluate.sbatch")
  G=$(sb --dependency=afterany:$BT --job-name=tp_eval_gather --mem=2G $PEVAL --export="$EXP,EVAL_STEP=gather" --output="$LOG/%x_%j.out" "$CODE_DIR/tp_evaluate.sbatch")
  echo "run=$RUN_ID origin=$ORIGIN seed=$SEED select=$S prepare=$P boot=$BT gather=$G"
fi

#!/bin/bash
# Fail-closed demonstrations on COPIES of a technical-smoke run (never on the originals). Each case must exit 3
# (REFUSED). Required env: ORIG_ROOT PROTOCOL RUN_ID ORIGIN SEED PRIV_ROOT CODE_DIR AGG_OUT
#SBATCH --job-name=tp_failclosed
#SBATCH --partition=ou_sloan_batch,mit_normal,mit_preemptable
# rocky8 only: sched_mit_sloan_batch is CentOS 7 (bash 4.2, glibc 2.17 libm): excluded for bit reproducibility
#SBATCH --constraint=rocky8
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=01:00:00
set -euo pipefail
: "${ORIG_ROOT:?}" "${PROTOCOL:?}" "${RUN_ID:?}" "${ORIGIN:?}" "${SEED:?}" "${PRIV_ROOT:?}" "${CODE_DIR:?}" "${AGG_OUT:?}"
[[ "$RUN_ID" == smoke-* ]] || { echo "demo runs on smoke runs only" >&2; exit 2; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
export NPY_DISABLE_CPU_FEATURES="AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"  # cross-node bit reproducibility (see tp_freeze.NUMERIC_ENV)
PY=("$HOME/.conda/envs/fairness_env/bin/python3" -I)
W=$PRIV_ROOT/qc/failclosed_${RUN_ID}_${SLURM_JOB_ID}
SRC=$PRIV_ROOT/run=$RUN_ID
mkdir -p "$W"
FAIL=0
expect() { local name=$1 want=$2; shift 2; set +e; "$@" > "$W/$name.log" 2>&1; local rc=$?; set -e
  echo "CASE $name exit=$rc expected=$want :: $(grep -m1 -E 'REFUSED|Error|error' "$W/$name.log" || true)"; [[ $rc == "$want" ]] || FAIL=1; }
mk() { local d=$W/$1/run=$RUN_ID; mkdir -p "$d/origin=$ORIGIN" "$d/sealed_E"
  cp -r "$SRC/origin=$ORIGIN/seed=$SEED" "$d/origin=$ORIGIN/"; cp -r "$SRC/sealed_E/origin=$ORIGIN" "$d/sealed_E/"
  if [[ "${2:-}" == withsel ]]; then mkdir -p "$d/selection/origin=$ORIGIN" "$W/$1/agg/run=$RUN_ID/origin=$ORIGIN/seed=$SEED"
    cp -r "$SRC/selection/origin=$ORIGIN/seed=$SEED" "$d/selection/origin=$ORIGIN/"
    cp -r "$AGG_OUT/run=$RUN_ID/origin=$ORIGIN/seed=$SEED/selection" "$W/$1/agg/run=$RUN_ID/origin=$ORIGIN/seed=$SEED/"; fi; }
SEL=("${PY[@]}" "$CODE_DIR/tp_select.py" --orig-root "$ORIG_ROOT" --protocol "$PROTOCOL" --run-id "$RUN_ID" --origin "$ORIGIN" --seed "$SEED" --technical-smoke)
EVP=("${PY[@]}" "$CODE_DIR/tp_evaluate.py" prepare --orig-root "$ORIG_ROOT" --protocol "$PROTOCOL" --run-id "$RUN_ID" --origin "$ORIGIN" --seed "$SEED" --technical-smoke)
FIT=("${PY[@]}" "$CODE_DIR/tp_fit.py" --orig-root "$ORIG_ROOT" --origin "$ORIGIN" --seed "$SEED" --task 0)
B="origin=$ORIGIN/seed=$SEED"

mk A; rm -r "$W/A/run=$RUN_ID/$B/task=05"
expect missing_task 3 "${SEL[@]}" --priv-root "$W/A" --agg-out "$W/A/agg"
mk Bd; cp "$W/Bd/run=$RUN_ID/$B/task=06/meta.json" "$W/Bd/run=$RUN_ID/$B/task=07/meta.json"
expect duplicate_task_meta 3 "${SEL[@]}" --priv-root "$W/Bd" --agg-out "$W/Bd/agg"
mk C; "${PY[@]}" -c "import json,sys;p=sys.argv[1];m=json.load(open(p));m['seed']=2026;open(p,'w').write(json.dumps(m))" "$W/C/run=$RUN_ID/$B/task=07/meta.json"
expect mismatched_meta_seed 3 "${SEL[@]}" --priv-root "$W/C" --agg-out "$W/C/agg"
mk D withsel; S="$W/D/run=$RUN_ID/selection/$B"
printf ' ' >> "$S/selection.json"
expect tampered_selection_artifact 3 "${EVP[@]}" --priv-root "$W/D" --agg-out "$W/D/agg"
"${PY[@]}" -c "import json,sys,hashlib;d=sys.argv[1];s=json.load(open(d+'/SEALED.json'));s['artifacts']['selection.json']=hashlib.sha256(open(d+'/selection.json','rb').read()).hexdigest();open(d+'/SEALED.json','w').write(json.dumps(s,sort_keys=True,indent=1)+'\n')" "$S"
expect tampered_SEALED_consistently 3 "${EVP[@]}" --priv-root "$W/D" --agg-out "$W/D/agg"
rm "$S/SEALED.json"
expect missing_SEALED 3 "${EVP[@]}" --priv-root "$W/D" --agg-out "$W/D/agg"
expect missing_ORIG_ROOT_dir 3 "${PY[@]}" "$CODE_DIR/tp_select.py" --orig-root /nonexistent/orig --protocol "$PROTOCOL" --run-id "$RUN_ID" --origin "$ORIGIN" --seed "$SEED" --priv-root "$W/A" --agg-out "$W/A/agg" --technical-smoke
expect smoke_with_nonsmoke_run_id 3 "${FIT[@]}" --protocol "$PROTOCOL" --run-id p9-demo --priv-root "$W/F" --technical-smoke
expect substantive_with_smoke_run_id 3 "${FIT[@]}" --protocol "$PROTOCOL" --run-id smoke-demo --priv-root "$W/F"
sed 's/"publication": false/"publication": "no"/' "$PROTOCOL" > "$W/protocol_edited.json"
expect edited_protocol 3 "${FIT[@]}" --protocol "$W/protocol_edited.json" --run-id smoke-demo --priv-root "$W/F" --technical-smoke
expect private_root_inside_repo 3 "${FIT[@]}" --protocol "$PROTOCOL" --run-id smoke-demo --priv-root "$CODE_DIR/out/should_not_exist" --technical-smoke
rm -rf "$W/A" "$W/Bd" "$W/C" "$W/D"
echo "ALL_CASES_REFUSED=$([[ $FAIL == 0 ]] && echo yes || echo NO)"
exit $FAIL

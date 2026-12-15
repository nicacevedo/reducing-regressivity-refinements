#!/bin/bash
# Post-hoc stage for one origin; submit with --dependency=afterok:<fit array job id>.
# Extra variables: STAGE2_CODE (research/closure_stage2_2026-12-15), AGG_OUT (aggregate output dir).
#SBATCH --job-name=trackp_posthoc
#SBATCH --partition=sched_mit_sloan_batch,mit_normal
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
set -euo pipefail
export OMP_NUM_THREADS=2
"$HOME/.conda/envs/fairness_env/bin/python3" -I "$REPO/research/closure_stage2_execution_2026-12-15/track_p_posthoc.py" \
  "$PRIV_OUT/fits" "$PROTOCOL" "$ORIGIN" "$STAGE2_CODE" "$REPO/research/canonical_data_map_2026-12-14" "$AGG_OUT"

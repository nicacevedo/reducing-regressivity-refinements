#!/bin/bash
# W01 parity: CCAO assessr 0.6.0 (GitHub tag 0.6.0, tarball sha256 4e62f0a0...) vs the v1 formulas
# (recompute_v1_table6.py) on the frozen v1 Table 6 configurations.
# Usage: assessr_parity.sh ORIGINAL_PROJECT_ROOT WORK_DIR OUT_CSV
# Per-sale (prediction, sale price) pairs are written to WORK_DIR only for the duration of the run
# and deleted afterwards; only aggregates are written to OUT_CSV. Requires R 4.5.2 with assessr.
set -euo pipefail
ROOT=$1; WORK=$2; OUT=$3; HERE=$(cd "$(dirname "$0")" && pwd)
RB=${RBIN:?set RBIN to the directory containing Rscript (R 4.5.2 with assessr 0.6.0)}
mkdir -p "$WORK"; trap 'rm -f "$WORK"/pairs_*.csv' EXIT
python3 -I - "$ROOT" "$WORK" "$HERE" <<'PY'
import sys, os, numpy as np, pandas as pd
root, work, here = sys.argv[1:4]
sys.argv = ["x", root, "/dev/null"]
src = open(os.path.join(here, "recompute_v1_table6.py")).read().replace('if __name__ == "__main__":', "if False:")
ns = {}; exec(src, ns)
cmap = pd.read_csv(os.path.join(root, "analysis/p0_major_revision_validation/configs/frozen_config_map.csv"))
rows = []
for stage in ("heldout", "forward_2025"):
    for label, model, rho in ns["CONFIGS"]:
        c = cmap[(cmap.stage == stage) & (cmap.model_name == model) & (cmap.root != "baseline_reporting")]
        c = c.iloc[(c.rho - rho).abs().argsort()[:1]]
        d = pd.read_parquet(os.path.join(root, c.pred_file.iloc[0]), columns=["row_id", "y_true_log", "y_pred_log"])
        y, f = d.y_true_log.to_numpy(float), d.y_pred_log.to_numpy(float)
        tag = f"{stage}__{label.replace(' ', '_')}"
        pd.DataFrame({"est": np.exp(f), "sale": np.exp(y)}).to_csv(os.path.join(work, f"pairs_{tag}.csv"), index=False)
        m = ns["metrics"](y, f)
        rows.append(dict(tag=tag, py_COD=m["COD"], py_PRD=m["PRD"], py_PRB=m["PRB"], py_MKI=m["MKI"]))
pd.DataFrame(rows).to_csv(os.path.join(work, "py_metrics.csv"), index=False)
PY
"$RB/Rscript" - "$WORK" <<'R'
suppressMessages(library(assessr))
w <- commandArgs(TRUE)[1]
fs <- list.files(w, pattern = "^pairs_.*\\.csv$", full.names = TRUE)
res <- do.call(rbind, lapply(fs, function(f) {
  d <- read.csv(f)
  data.frame(tag = sub("^pairs_(.*)\\.csv$", "\\1", basename(f)),
             R_COD = cod(d$est / d$sale), R_PRD = prd(d$est, d$sale),
             R_PRB = prb(d$est, d$sale), R_MKI = mki(d$est, d$sale))
}))
write.csv(res, file.path(w, "r_metrics.csv"), row.names = FALSE)
R
python3 -I - "$WORK" "$OUT" <<'PY'
import sys, pandas as pd
w, out = sys.argv[1:3]
d = pd.read_csv(f"{w}/py_metrics.csv").merge(pd.read_csv(f"{w}/r_metrics.csv"), on="tag")
for k in ("COD", "PRD", "PRB", "MKI"):
    d[f"absdiff_{k}"] = (d[f"py_{k}"] - d[f"R_{k}"]).abs()
d.to_csv(out, index=False)
print(d[[c for c in d.columns if c.startswith("absdiff")]].max().to_string())
PY

#!/usr/bin/env python3
"""S1 stage 1 (C/M/V only): fit the 26 flexible maps + affine reference for each of the 18 core source scores,
rematch on M, compute V metrics, select one flexible map per source on V, run the reproduction gates against p1,
and seal. Never opens E labels or E prediction rows (tp_select.load_dev drops E rows after the lineage check).

Usage: python3 -I s1_select.py --origin O --seed S --priv-root D --agg-out OUT
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

import ext_common as X  # noqa: E402
import s1_core as S1  # noqa: E402
from ext_common import TC, Refused  # noqa: E402
from tp_select import load_dev, load_metas, verify_sealed  # noqa: E402

V_KEYS = ("rmse", "beta", "prb", "vei", "cod", "median_ratio", "displacement")
SEL_FILES = ("candidate_ledger.json", "maps.json", "selection.json", "qc.json")


def close(a, b):
    return bool(np.isclose(a, b, rtol=1e-9, atol=1e-12))


def verify_p1_bank(pp, metas, P, psha):
    """The p1 bank must be the bank sealed in the p1 selection (identity, code, per-task dev content)."""
    sealed, sel = verify_sealed(pp["sel"])
    bank = sel["bank"]
    if len(metas) != 22 or [m["task"] for m in metas] != list(range(22)):
        raise Refused("p1 bank does not have exactly tasks 0..21")
    for m in metas:
        if m.get("run_id") != X.SOURCE_RUN or m.get("protocol_sha256") != psha or m.get("technical_smoke") is not False:
            raise Refused(f"task {m['task']}: not a substantive p1 fit under the frozen protocol")
        for k in ("code_sha256", "data_sha256", "feature_sha256", "config_sha256", "alignment_sha256"):
            if m.get(k) != metas[0].get(k):
                raise Refused(f"task {m['task']}: mixed {k} within bank")
    if [(t["task"], t["pred_dev_content_sha256"]) for t in bank["tasks"]] != [(m["task"], m["pred_dev_content_sha256"]) for m in metas] \
            or bank["labels_dev_sha256"] != metas[0]["labels_dev_sha256"]:
        raise Refused("p1 bank differs from the bank recorded in the sealed p1 selection")
    tasks = X.task_table(P)
    for m in metas:
        if (m["family"], float(m["rho"])) != (tasks[m["task"]][0], float(tasks[m["task"]][1])):
            raise Refused(f"task {m['task']}: family/rho differ from the protocol task table")
    return sealed, sel, tasks


def run(origin, seed, priv_root, agg_out, log=print):
    A, asha = X.load_addendum()
    proto, psha, P = X.load_original_protocol()
    if psha != A["original_protocol"]["sha256"]:
        raise Refused("original protocol hash differs from the addendum")
    if origin not in A["origins"] or seed not in A["seeds"]:
        raise Refused("origin/seed not in the addendum")
    S = A["S1"]
    if (S["r"], S["tau"], S["rmse_budget_vs_native_affine"], S["matching_tolerance"]) != (P["primary_r"], P["tau"], P["budget"], P["match_tol"]):
        raise Refused("addendum S1 constants differ from the original protocol constants")
    if [float(x) for x in S["map_pool"]["quad"]["lambdas"]] != [float(x) for x in P["lambdas"]] \
            or list(S["map_pool"]["hinge"]["knots"]) != list(P["knots"]):
        raise Refused("addendum map pool differs from the original protocol grid")
    priv = X.resolve_private_root(priv_root)
    pp = X.p1_paths(priv, origin, seed)
    out_dir = os.path.join(X.ext_paths(priv, "s1_selection", origin, seed))
    if os.path.lexists(out_dir):
        log(json.dumps(dict(status="s1_selection_already_sealed_not_modified", dir=out_dir)))
        return out_dir
    t0 = time.time()
    metas, _ = load_metas(pp["bank"])
    metas.sort(key=lambda m: m["task"])
    sealed_p1, sel_p1, tasks = verify_p1_bank(pp, metas, P, psha)
    ledger_p1 = {c["id"]: c for c in json.load(open(os.path.join(pp["sel"], "candidate_ledger.json")))["candidates"]}
    maps_p1 = json.load(open(os.path.join(pp["sel"], "maps.json")))
    keys, blk, y, scores = load_dev(pp["bank"], metas)            # E rows dropped inside

    w = np.isin(blk, ["C", "M", "V"])
    wy, wblk = y[w], blk[w]
    ws = {t: scores[t][w] for t in S["core_tasks"]}
    C, M, V = wblk == "C", wblk == "M", wblk == "V"
    s0 = ws[0]
    beta_C = TC.CL.slope(wy[C], s0[C])
    beta_M = TC.CL.slope(wy[M], s0[M])
    if beta_C != maps_p1["beta"]["beta_native_C"] or beta_M != maps_p1["beta"]["beta_native_M"]:
        raise Refused("native C/M slopes differ from p1 (bitwise)")
    R = TC.rid(P["primary_r"])

    # ---- candidates, maps, V metrics
    cands, maps = [], {}
    for t in S["core_tasks"]:
        cs, ms = S1.build_source(t, tasks, wy, wblk, ws[t], P, seed, beta_C, beta_M)
        for c in cs:
            if c["status"] == "ok":
                g = S1.candidate_values(c, ms, ws[t])
                mv, why = TC.v_metrics(wy[V], g[V], s0[V])
                if mv is None:
                    c.update(status="failed", reason=why)
                else:
                    c["V"] = mv
        cands += cs
        maps.update(ms)
    exp = S["expected_counts"]
    n_aff = sum(c["setting"] == "affine" for c in cands)
    if len(cands) != exp["sources"] // 9 * 27 or n_aff != exp["sources"] // 9:
        raise Refused(f"candidate count {len(cands)} / affine {n_aff} differs from the frozen budget per bank")
    if len({c["id"] for c in cands}) != len(cands):
        raise Refused("duplicate candidate ids")

    # ---- reproduction gates
    gates = dict(native_maps=[], affine_references=[], native_flex_V=[])
    by = {c["id"]: c for c in cands}
    for st in S1.settings(P):
        key = S1.map_key(0, tasks, st["setting"])
        mine, theirs = maps.get(key), maps_p1["maps"].get(st["p1_map"])
        same = mine is not None and theirs is not None and X.canonical_json_bytes(mine) == X.canonical_json_bytes(theirs)
        gates["native_maps"].append(dict(setting=st["setting"], p1_map=st["p1_map"], spec_identical=bool(same)))
        cid = S1.cand_id(0, tasks, st["setting"])
        p1id = f"{R}|{st['p1_map'].split('|', 1)[1] if st['p1_map'].startswith(R) else st['p1_map']}|rematched"
        a, b = by[cid], ledger_p1.get(p1id)
        okV = a["status"] == "ok" and b is not None and b["status"] == "ok" and all(close(a["V"][k], b["V"][k]) for k in V_KEYS)
        gates["native_flex_V"].append(dict(id=cid, p1_id=p1id, V_reproduced=bool(okV),
                                           both_failed=bool(a["status"] != "ok" and b is not None and b["status"] != "ok"
                                                            and a["reason"] == b["reason"])))
    for t in S["core_tasks"]:
        fam, rho = tasks[t]
        cid = S1.cand_id(t, tasks, "affine")
        p1id = f"{R}|affine" if t == 0 else f"{R}|{TC.task_id(t, fam, rho)}|rematched"
        a, b = by[cid], ledger_p1.get(p1id)
        ok = a["status"] == "ok" and b is not None and b["status"] == "ok" and all(close(a["V"][k], b["V"][k]) for k in V_KEYS) \
            and a["post"] == maps_p1["candidates"][p1id]["post"]
        gates["affine_references"].append(dict(task=t, id=cid, p1_id=p1id, reproduced=bool(ok)))
    g_native_maps = all(g["spec_identical"] for g in gates["native_maps"])
    g_native_V = all(g["V_reproduced"] or g["both_failed"] for g in gates["native_flex_V"])
    g_aff = all(g["reproduced"] for g in gates["affine_references"])
    gate_ok = g_native_maps and g_native_V and g_aff

    # ---- selection (V only), per source
    naff = by[S1.cand_id(0, tasks, "affine")]
    rows_by_task = {t: [c for c in cands if c["task"] == t] for t in S["core_tasks"]}
    selection = S1.select_per_source(rows_by_task, naff["V"], P)
    for c in cands:
        e = selection[c["task"]]["eligibility"].get(c["id"])
        c["eligibility"] = e
        c["selected"] = selection[c["task"]]["selected"] == c["id"]
    # p1 consistency: the native selection must equal the p1 A3 reference (same rule, same pool)
    fams = sel_p1["analysis"]["per_r"][R]["A"][repr(P["tau"])]["families"]
    p1_best = sorted((ledger_p1[fams[f]["selected"]]["V"]["rmse"], fams[f]["selected"]) for f in TC.SCORE_ONLY_A3
                     if fams[f]["selected"])
    p1_native_sel = p1_best[0][1] if p1_best else None
    mine_native = selection[0]["selected"]
    mine_native_p1 = None if mine_native is None else mine_native.replace(f"S1|{S1.src_label(0, tasks)}|", f"{R}|")
    gates["native_selection_equals_p1_A3_reference"] = dict(p1=p1_native_sel, s1=mine_native, s1_as_p1=mine_native_p1,
                                                            equal=mine_native_p1 == p1_native_sel)
    gate_ok = gate_ok and gates["native_selection_equals_p1_A3_reference"]["equal"]
    fixed = dict(native=0, custom_zero=1)
    for fam in ("direct", "surrogate"):
        sid = fams[fam]["selected"]
        fixed[f"selected_{fam}"] = None if sid is None else ledger_p1[sid]["task"]

    ident = dict(schema="s1_selection/1", run_id=X.EXT_RUN, source_run=X.SOURCE_RUN, origin=origin, seed=seed,
                 addendum_sha256=asha, protocol_sha256=psha, ext_code_sha256=X.ext_code_sha256(), git_head=X.git_head(),
                 p1_SEALED_sha256=X.sha256_file(os.path.join(pp["sel"], "SEALED.json")),
                 p1_code_sha256=metas[0]["code_sha256"], labels_dev_sha256=metas[0]["labels_dev_sha256"],
                 pred_dev_content_sha256={m["task"]: m["pred_dev_content_sha256"] for m in metas if m["task"] in S["core_tasks"]},
                 host=socket.gethostname(), slurm_job_id=os.environ.get("SLURM_JOB_ID"),
                 finished_utc=datetime.now(timezone.utc).isoformat(), seconds=round(time.time() - t0, 1))
    from tp_freeze import numeric_env
    ident["numeric_env"] = numeric_env()
    n_failed = sum(c["status"] != "ok" for c in cands)
    qc = dict(**ident, gates=gates, gate_native_maps=g_native_maps, gate_native_flex_V=g_native_V, gate_affine_references=g_aff,
              all_gates_passed=bool(gate_ok), n_candidates=len(cands), n_failed=n_failed,
              failures=sorted({c["reason"] for c in cands if c["status"] != "ok"}),
              n_unavailable_sources=sum(v["selected"] is None for v in selection.values()),
              E_access="none: load_dev drops E rows after the lineage check; the sealed E label file is never opened in this stage",
              beta_native_C=beta_C, beta_native_M=beta_M, beta_star_M=(1 - P["primary_r"]) * beta_M)
    selection_doc = dict(**ident, fixed_cross_tasks=fixed,
                         per_source={str(t): {k: v for k, v in d.items() if k != "eligibility"} for t, d in selection.items()},
                         native_affine_V=naff["V"], tau=P["tau"], budget=P["budget"])
    ledger_doc = dict(**ident, candidates=cands)
    maps_doc = dict(**ident, maps=maps)

    tmp = X.make_tmp_dir(os.path.dirname(out_dir), "s1sel")
    arts = {}
    for name, doc in (("candidate_ledger.json", ledger_doc), ("maps.json", maps_doc), ("selection.json", selection_doc),
                      ("qc.json", qc)):
        arts[name] = X.write_json_once(os.path.join(tmp, name), doc)
    if not gate_ok:
        X.write_json_once(os.path.join(tmp, "GATE_FAILED.json"), dict(**ident, artifacts=arts))
        X.publish_dir(tmp, out_dir + ".GATE_FAILED")
        raise Refused(f"S1 reproduction gate failed for {origin}/{seed}; quarantined; see qc.json")
    X.write_json_once(os.path.join(tmp, "SEALED.json"), dict(**ident, artifacts=arts))
    if not X.publish_dir(tmp, out_dir):
        log(json.dumps(dict(status="another_writer_sealed_first")))
    sealed_sha = X.sha256_file(os.path.join(out_dir, "SEALED.json"))
    if agg_out:
        ad = os.path.join(os.path.realpath(agg_out), f"run={X.EXT_RUN}", "S1", f"origin={origin}", f"seed={seed}")
        os.makedirs(ad, exist_ok=True)
        for name, doc in (("selection.json", selection_doc), ("qc.json", qc),
                          ("candidate_ledger_V.json", dict(**ident, candidates=[{k: v for k, v in c.items() if k != "post"} for c in cands])),
                          ("SEALED_anchor.json", dict(**ident, SEALED_sha256=sealed_sha, artifacts=arts))):
            p = os.path.join(ad, name)
            if not os.path.exists(p):
                X.write_json_once(p, doc)
    log(json.dumps(dict(status="s1_sealed", dir=out_dir, n_candidates=len(cands), n_failed=n_failed, gates=bool(gate_ok),
                        unavailable=[t for t, v in selection.items() if v["selected"] is None], seconds=ident["seconds"])))
    return out_dir


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--origin", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--priv-root", required=True)
    ap.add_argument("--agg-out", default=None)
    a = ap.parse_args(argv)
    from tp_freeze import require_numeric_env
    require_numeric_env()
    run(a.origin, a.seed, a.priv_root, a.agg_out)


if __name__ == "__main__":
    main()

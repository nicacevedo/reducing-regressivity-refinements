#!/usr/bin/env python3
"""Track P stage 3: evaluate the frozen selection on E, in three steps (never reselects, never refits).

  prepare  Refuses unless SEALED.json exists, every sealed hash verifies and the aggregate SEALED.json anchor
           (written by tp_select) is byte-identical. Re-validates the bank, only then opens the sealed E labels.
           Applies the frozen maps; gates: M rematch and every V metric reproduced. E metrics for EVERY candidate
           (failed / non-finite ones listed with status, never dropped): rmse, mse, mean error, beta, PRB, approved
           R7 VEI point + Step 6 interval/status, COD, PRD, median ratio, Delta_NL and G (canonical estimator),
           direction diagnostics, displacement, and for rematched forms the normalized covariance transfer check.
           Writes evaluation/.../prepared/ (atomic): e_metrics.json, boot_plan.json, boot_inputs.npz, PREPARED.json.
  boot     One array task per (contrast, cluster type): paired cluster bootstrap (999 reps, fixed seed per
           contrast x cluster, approved R7 VEI every replicate; a failed replicate raises). Writes boot/job=NNN.json
           once (no-clobber). Indices beyond the plan exit 0 (the array is sized to the maximum, 42).
  gather   Refuses unless every planned job output exists exactly once, matches the plan and its input hash.
           Assembles contrasts (90%/95% intervals, equivalence classification, Holm across rho for A6), writes
           evaluation/.../final/ (atomic) and the aggregate copy AGG_OUT/run=<id>/origin=<o>/seed=<s>/evaluation/.

Usage:
  python3 -I tp_evaluate.py {prepare|boot|gather} --orig-root R --protocol P --run-id ID --origin O --seed S
                            --priv-root D --agg-out OUT [--technical-smoke] [--task-index I]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import tp_core as TC  # noqa: E402
from tp_freeze import (Refused, canonical_json_bytes, check_identity, check_run_id, code_sha256, content_digest,  # noqa: E402
                       link_once, load_protocol, make_tmp_dir, publish_dir, resolve_existing_dir, resolve_private_root,
                       sha256_bytes, sha256_file, task_table)
from tp_select import COMMON, build_manifest, load_dev, load_metas, paths, validate_bank22, verify_sealed  # noqa: E402

CLUSTERS = ("pin", "township", "sale_month")
PREP_FILES = ("e_metrics.json", "boot_plan.json", "boot_inputs.npz")
FINAL_FILES = ("contrasts.json", "eval_summary.json")


def max_jobs(P):
    # +1 optional B1core contrast (only when the B selection is an exposure-informed strong-Direct candidate)
    return len(CLUSTERS) * (5 + len(P["surrogate"]) + 1 + 1)


def contrast_seed(cid, cl):
    return int(hashlib.sha256(f"track_p|{cid}|{cl}".encode()).hexdigest()[:8], 16)


def _setup(protocol, run_id, origin, seed, priv_root, agg_out, mode, pin, allow_tmp):
    proto, psha, P = load_protocol(protocol, mode, pin=pin)
    check_run_id(run_id, mode)
    check_identity(P, origin, seed)
    priv = resolve_private_root(priv_root, allow_tmp=allow_tmp)
    agg = os.path.realpath(agg_out)
    pth = paths(priv, run_id, origin, seed)
    pth.update(prep=os.path.join(pth["ev"], "prepared"), boot=os.path.join(pth["ev"], "boot"), final=os.path.join(pth["ev"], "final"))
    # sealed selection first, plus the independent aggregate anchor
    sealed, sel = verify_sealed(pth["sel"])
    anchor = os.path.join(agg, f"run={run_id}", f"origin={origin}", f"seed={seed}", "selection", "SEALED.json")
    if not os.path.isfile(anchor) or open(anchor, "rb").read() != open(os.path.join(pth["sel"], "SEALED.json"), "rb").read():
        raise Refused("aggregate SEALED.json anchor missing or different from the private SEALED.json")
    for k, v in dict(run_id=run_id, origin=origin, seed=seed, mode=mode, protocol_sha256=psha).items():
        if sel.get(k) != v or sealed.get(k) != v:
            raise Refused(f"sealed selection {k} != {v!r}")
    ident = dict(run_id=run_id, origin=origin, seed=seed, mode=mode, technical_smoke=mode == "technical_smoke",
                 not_for_analysis=mode == "technical_smoke", protocol_sha256=psha)
    return proto, psha, P, pth, agg, sel, ident


def verify_done(d, marker, files):
    p = os.path.join(d, marker)
    if not os.path.isfile(p):
        raise Refused(f"{d} exists without {marker}; never overwritten")
    done = json.load(open(p))
    if set(done.get("artifacts", {})) != set(files) or set(os.listdir(d)) != set(files) | {marker}:
        raise Refused(f"{d}: content differs from {marker}")
    for name, sha in done["artifacts"].items():
        if sha256_file(os.path.join(d, name)) != sha:
            raise Refused(f"{d}/{name} hash mismatch")
    return done


# =============================================================================== prepare
def run_prepare(*, protocol, run_id, origin, seed, priv_root, orig, mode, agg_out, pin=True, allow_tmp=False, log=print):
    proto, psha, P, pth, agg, sel, ident = _setup(protocol, run_id, origin, seed, priv_root, agg_out, mode, pin, allow_tmp)
    tasks = task_table(P)
    if os.path.lexists(pth["prep"]):
        verify_done(pth["prep"], "PREPARED.json", PREP_FILES)
        log(json.dumps(dict(status="prepared_already_not_modified", dir=pth["prep"])))
        return pth["prep"]

    # ---- bank re-validation and equality with the bank recorded at selection
    metas, _ = load_metas(pth["bank"])
    metas.sort(key=lambda m: m["task"])
    manifest = build_manifest(dict(run_id=run_id, origin=origin, seed=seed), P, psha, mode, orig, metas[0], proto)
    validate_bank22(manifest, metas, tasks, mode)
    bank = sel["bank"]
    if any(bank[k] != manifest[k] for k in COMMON) or bank["labels_dev_sha256"] != metas[0]["labels_dev_sha256"] \
            or [(t["task"], t["pred_dev_content_sha256"]) for t in bank["tasks"]] != [(m["task"], m["pred_dev_content_sha256"]) for m in metas]:
        raise Refused("bank differs from the bank recorded in the sealed selection")

    # ---- full prediction files and sealed E labels (first E access)
    for m in metas:
        if sha256_file(os.path.join(pth["bank"], f"task={m['task']:02d}", "predictions.parquet")) != m["pred_sha256"]:
            raise Refused(f"task {m['task']}: predictions.parquet sha256 mismatch")
    m0 = metas[0]
    if m0.get("sealed_E_relpath") != os.path.join("sealed_E", f"origin={origin}", "labels_E.parquet"):
        raise Refused("unexpected sealed E path in task 0 meta")
    ep = os.path.join(pth["run"], m0["sealed_E_relpath"])
    if sha256_file(ep) != m0["labels_E_sha256"]:
        raise Refused("sealed labels_E.parquet sha256 mismatch")
    from tp_data import feature_rows_digest
    labE = pd.read_parquet(ep)
    if feature_rows_digest(labE) != m0["labels_E_rows_sha256"]:
        raise Refused("sealed labels_E content mismatch")
    keysE = labE["stable_key"].astype(str).to_numpy()
    yE = labE["y_true_log"].to_numpy(float)
    keys, blk, y, sdev = load_dev(pth["bank"], metas)
    sE = {}
    for m in metas:
        df = pd.read_parquet(os.path.join(pth["bank"], f"task={m['task']:02d}", "predictions.parquet"))
        e = df["block"].astype(str).to_numpy() == "E"
        k = df["stable_key"].astype(str).to_numpy()[e]
        f = df["y_pred_log"].to_numpy(float)[e]
        if not np.array_equal(k, keysE) or content_digest(k, f) != m["pred_E_content_sha256"]:
            raise Refused(f"task {m['task']}: E prediction rows mismatch")
        sE[m["task"]] = f
    s0C = sdev[0][blk == "C"]
    cmin, cmax = float(s0C.min()), float(s0C.max())

    # ---- rows M, V (development) and E; predictors by key
    mv = np.isin(blk, ["M", "V"])
    wkeys = np.concatenate([keys[mv], keysE])
    wblk = np.concatenate([blk[mv], np.full(len(keysE), "E")])
    wy = np.concatenate([y[mv], yE])
    wsc = {t: np.concatenate([sdev[t][mv], sE[t]]) for t in sdev}
    X = orig.load_predictors_by_key(wkeys)
    for b in "MVE":
        if feature_rows_digest(X[wblk == b]) != m0["feature_rows_sha256"][b]:
            raise Refused(f"predictor rows for block {b} differ from the fit-time canonical loader")

    # ---- frozen maps -> values; reproduction gates on M and V
    maps_doc = json.load(open(os.path.join(pth["sel"], "maps.json")))
    ledger = json.load(open(os.path.join(pth["sel"], "candidate_ledger.json")))["candidates"]
    cands = [dict(id=cid, **spec) for cid, spec in sorted(maps_doc["candidates"].items())]
    if [c["id"] for c in cands] != [c["id"] for c in ledger]:
        raise Refused("maps.json and candidate ledger list different candidates")
    by_id = {c["id"]: c for c in ledger}
    rt, cache = TC.Runtime(maps_doc["maps"]), {}
    M, V, E = wblk == "M", wblk == "V", wblk == "E"
    yM, yV = wy[M], wy[V]
    beta_star = {TC.rid(float(r)): v for r, v in maps_doc["beta"]["beta_star"].items()}
    vals, src = {}, {}
    for c in cands:
        if c["status"] != "ok":
            continue
        h = np.asarray(TC.source_values(c, wsc, rt, X, cache), float)
        g = TC.apply_post(c["post"], h)
        vals[c["id"]], src[c["id"]] = g, h
        L = by_id[c["id"]]
        if L["form"] in ("rematched", "affine"):
            bs = beta_star[TC.rid(L["r"])]["beta_star_M"]
            if abs(g[M].mean() - yM.mean()) > P["match_tol"] or abs(TC.CL.slope(yM, g[M]) - bs) > P["match_tol"]:
                raise Refused(f"{c['id']}: frozen M rematch not reproduced")
        mv_, _ = TC.v_metrics(yV, g[V], wsc[0][V])
        for k in ("rmse", "beta", "prb", "vei", "cod", "median_ratio", "displacement"):
            if mv_ is None or not np.isclose(mv_[k], L["V"][k], rtol=1e-9, atol=1e-12):
                raise Refused(f"{c['id']}: V metric {k} not reproduced from frozen maps")

    # ---- E metrics for every candidate
    s0E = wsc[0][E]
    erows = []
    for L in ledger:
        row = dict(id=L["id"], r=L["r"], form=L["form"], family=L["family"], mechanism=L["mechanism"],
                   complexity=L["complexity"], selection_status=L["status"], selected_in=L["selected_in"])
        if L["status"] != "ok":
            row.update(E_status="not_evaluated_failed_at_selection", E_reason=L["reason"])
        else:
            g = vals[L["id"]][E]
            if not np.isfinite(g).all():
                row.update(E_status="nonfinite_E", E_reason=f"{int((~np.isfinite(g)).sum())} non-finite E predictions")
            else:
                try:
                    row.update(E_status="ok", E_reason=None, E=TC.e_metrics(yE, g, s0E))
                except ValueError as exc:
                    row.update(E_status="E_metric_failure", E_reason=str(exc))
            if L["form"] in ("rematched", "affine") and row["E_status"] == "ok":
                h, gg = src[L["id"]], vals[L["id"]]
                bs = beta_star[TC.rid(L["r"])]["beta_star_M"]
                kM, BM = TC.CL.cov(h[M], yM), float(np.var(yM))
                kE, BE = TC.CL.cov(h[E], yE), float(np.var(yE))
                realized = TC.CL.cov(gg[E], yE) / BE
                predicted = (1 + bs) * (kE / BE) / (kM / BM)
                row["transfer"] = dict(one_plus_beta_E_realized=realized, one_plus_beta_E_predicted=predicted,
                                       identity_abs_diff=abs(realized - predicted), normalized_cov_ratio_E_over_M=(kE / BE) / (kM / BM),
                                       one_plus_beta_star_M=1 + bs, E_beta_minus_beta_star_M=realized - 1 - bs)
        erows.append(row)
    n_out = int(((s0E < cmin) | (s0E > cmax)).sum())

    # ---- contrast plan (primary r, primary tau)
    R, tau = TC.rid(P["primary_r"]), repr(P["tau"])
    rec = sel["analysis"]["per_r"][R]
    fams = rec["A"][tau]["families"] or {}
    okE = {r_["id"] for r_ in erows if r_["E_status"] == "ok"}

    def pick(fam):
        d = fams.get(fam)
        return None if d is None else d["selected"]
    best_score = sorted((by_id[x]["V"]["rmse"], x) for x in (pick(f) for f in TC.SCORE_ONLY_A3) if x)
    defs = [("A1_surrogate_vs_affine", pick("surrogate"), rec["affine_id"], "primary"),
            ("A2_direct_vs_affine", pick("direct"), rec["affine_id"], "secondary"),
            ("A3_surrogate_vs_best_score_only", pick("surrogate"), best_score[0][1] if best_score else None, "secondary"),
            ("A4_surrogate_vs_resid_features", pick("surrogate"), pick("resid_features"), "secondary"),
            ("A5_resid_features_vs_resid_score", f"{R}|resid_features|rematched", f"{R}|resid_score|rematched", "secondary")]
    for t, (fam, rho) in enumerate(tasks):
        if fam == "surrogate":
            defs.append((f"A6_surrogate_vs_wiso|rho={rho!r}", f"{R}|{TC.task_id(t, fam, rho)}|rematched",
                         f"{R}|wiso|rho={rho!r}|rematched", "A6_family"))
    bsel = rec["B"]["selected"]
    strong = lambda x: x is not None and "direct_strong" in x   # exposure-informed (freeze: never a primary conclusion)
    defs.append(("B1_operational_vs_native", bsel, "native", "operational"))
    if strong(bsel):   # companion B excluding strong Direct, from the SEALED V ledger only (same guards and ranking)
        core = [x for x, L in by_id.items() if not strong(x)
                and (L.get("eligibility", {}).get(f"B_{R}") or {}).get("eligible") is True]
        bcore = min(core, key=lambda x: (by_id[x]["V"]["rmse"], by_id[x]["V"]["displacement"], by_id[x]["complexity"], x)) \
            if core else None
        defs.append(("B1core_operational_excluding_strong_direct_vs_native", bcore, "native", "operational_core"))
    contrasts, jobs = [], []
    for cid, a, b, role in defs:
        why = None
        if a is None or b is None:
            why = "B_infeasible_native_fallback" if cid.startswith("B1") else "A_family_infeasible_or_missing"
        elif a == b:
            why = "selected_is_reference"
        elif a not in okE or b not in okE:
            why = "candidate_not_evaluable_on_E"
        contrasts.append(dict(contrast=cid, role=role, candidate=a, reference=b, status="planned" if not why else "not_estimable",
                              exposure_informed=bool(strong(a)),
                              reason=why, candidate_A_eligible=None if a is None else by_id[a]["eligibility"].get(f"A_tau={P['tau']!r}"),
                              reference_A_eligible=None if b is None else by_id[b]["eligibility"].get(f"A_tau={P['tau']!r}")))
        if not why:
            jobs += [dict(job=len(jobs) + i, contrast=cid, cluster=cl, candidate=a, reference=b, seed=contrast_seed(cid, cl),
                          reps=P["reps"]) for i, cl in enumerate(CLUSTERS)]
    if len(jobs) > max_jobs(P):
        raise Refused("more bootstrap jobs than the array maximum")
    needed = sorted({j["candidate"] for j in jobs} | {j["reference"] for j in jobs})

    # ---- write prepared/ (atomic)
    tmp = make_tmp_dir(pth["ev"], "prepared")
    npz = os.path.join(tmp, "boot_inputs.npz")
    np.savez(npz, y=yE, pin=np.asarray(labE["meta_pin"].astype(str), dtype=str),
             township=np.asarray(labE["meta_township_code"].astype(str), dtype=str),
             sale_month=np.asarray(labE["sale_month"].astype(str), dtype=str), ids=np.array(needed, dtype=str),
             **{f"g{i}": vals[c][E] for i, c in enumerate(needed)})
    status_counts = pd.Series([r_["E_status"] for r_ in erows]).value_counts().sort_index().to_dict()
    docs = {"e_metrics.json": dict(schema="track_p_e_metrics/1", **ident, n_E=int(E.sum()), candidates=erows,
                                   E_status_counts=status_counts,
                                   E_native_score_outside_C_range=dict(n=n_out, frac=n_out / len(s0E), C_min=cmin, C_max=cmax)),
            "boot_plan.json": dict(schema="track_p_boot_plan/1", **ident, primary=dict(r=P["primary_r"], tau=P["tau"]),
                                   reps=P["reps"], margins=P["margins"], max_jobs=max_jobs(P), contrasts=contrasts, jobs=jobs,
                                   boot_inputs_sha256=sha256_file(npz),
                                   SEALED_sha256=sha256_file(os.path.join(pth["sel"], "SEALED.json")),
                                   labels_E_sha256=m0["labels_E_sha256"])}
    arts = {"boot_inputs.npz": sha256_file(npz)}
    for name, doc in docs.items():
        b = canonical_json_bytes(doc)
        with open(os.path.join(tmp, name), "xb") as fh:
            fh.write(b)
        arts[name] = sha256_bytes(b)
    with open(os.path.join(tmp, "PREPARED.json"), "xb") as fh:
        fh.write(canonical_json_bytes(dict(schema="track_p_prepared/1", **ident, artifacts=arts)))
    if not publish_dir(tmp, pth["prep"]):
        log(json.dumps(dict(status="another_writer_prepared_first")))
    verify_done(pth["prep"], "PREPARED.json", PREP_FILES)
    log(json.dumps(dict(status="prepared", dir=pth["prep"], E_status_counts=status_counts, n_jobs=len(jobs),
                        n_not_estimable=sum(c["status"] != "planned" for c in contrasts))))
    return pth["prep"]


def _load_plan(pth):
    verify_done(pth["prep"], "PREPARED.json", PREP_FILES)
    plan = json.load(open(os.path.join(pth["prep"], "boot_plan.json")))
    if sha256_file(os.path.join(pth["prep"], "boot_inputs.npz")) != plan["boot_inputs_sha256"]:
        raise Refused("boot inputs hash mismatch")
    return plan


# =============================================================================== boot (array task)
def run_boot(*, protocol, run_id, origin, seed, priv_root, mode, agg_out, task_index, pin=True, allow_tmp=False, log=print):
    _, _, P, pth, _, _, ident = _setup(protocol, run_id, origin, seed, priv_root, agg_out, mode, pin, allow_tmp)
    plan = _load_plan(pth)
    if not 0 <= task_index < plan["max_jobs"]:
        raise Refused("array index outside the planned maximum")
    if task_index >= len(plan["jobs"]):
        log(json.dumps(dict(status="no_job_for_index", index=task_index, n_jobs=len(plan["jobs"]))))
        return None
    job = plan["jobs"][task_index]
    os.makedirs(pth["boot"], exist_ok=True)
    final = os.path.join(pth["boot"], f"job={task_index:03d}.json")
    if os.path.lexists(final):
        log(json.dumps(dict(status="job_already_done_not_modified", job=task_index)))
        return final
    z = np.load(os.path.join(pth["prep"], "boot_inputs.npz"), allow_pickle=False)
    ids = list(z["ids"])
    res = TC.paired_cluster_ext(z["y"], z[f"g{ids.index(job['candidate'])}"], z[f"g{ids.index(job['reference'])}"],
                                z[job["cluster"]], reps=job["reps"], seed=job["seed"])
    out = dict(schema="track_p_boot_job/1", **ident, job=job, boot_inputs_sha256=plan["boot_inputs_sha256"], result=res)
    b = canonical_json_bytes(out)
    tmpf = os.path.join(pth["boot"], f".tmp-job={task_index:03d}-{os.getpid()}.json")
    with open(tmpf, "xb") as fh:
        fh.write(b)
    try:
        link_once(tmpf, final)
    except FileExistsError:
        os.unlink(tmpf)
        if open(final, "rb").read() != b:          # determinism finding; never overwrite
            with open(os.path.join(pth["boot"], f"conflict_job={task_index:03d}_{os.getpid()}.json"), "xb") as fh:
                fh.write(b)
    log(json.dumps(dict(status="job_done", job=task_index, contrast=job["contrast"], cluster=job["cluster"])))
    return final


# =============================================================================== gather
def run_gather(*, protocol, run_id, origin, seed, priv_root, mode, agg_out, pin=True, allow_tmp=False, log=print):
    _, _, P, pth, agg, _, ident = _setup(protocol, run_id, origin, seed, priv_root, agg_out, mode, pin, allow_tmp)
    if os.path.lexists(pth["final"]):
        verify_done(pth["final"], "EVAL_DONE.json", FINAL_FILES)
        _aggregate(pth, agg, run_id, origin, seed, ident)
        log(json.dumps(dict(status="evaluation_already_complete_not_modified", dir=pth["final"])))
        return pth["final"]
    plan = _load_plan(pth)
    expected = [f"job={j['job']:03d}.json" for j in plan["jobs"]]
    present = sorted(os.listdir(pth["boot"])) if os.path.isdir(pth["boot"]) else []
    conflicts = [p for p in present if p.startswith("conflict_")]
    if conflicts:
        raise Refused(f"bootstrap determinism conflicts: {conflicts}")
    done = [p for p in present if p.startswith("job=")]
    if done != expected:
        raise Refused(f"bootstrap outputs incomplete or unexpected: missing {sorted(set(expected) - set(done))}, "
                      f"extra {sorted(set(done) - set(expected))}")
    by_c = {c["contrast"]: dict(c, results={}) for c in plan["contrasts"]}
    job_hashes = {}
    for j, name in zip(plan["jobs"], expected):
        p = os.path.join(pth["boot"], name)
        out = json.load(open(p))
        job_hashes[name] = sha256_file(p)
        if out.get("job") != j or out.get("boot_inputs_sha256") != plan["boot_inputs_sha256"] or \
                any(out.get(k) != v for k, v in ident.items()):
            raise Refused(f"{name} does not match the plan")
        res = out["result"]
        if res["reps"] != j["reps"] or res["n_valid_reps"] != j["reps"] or res["seed"] != j["seed"]:
            raise Refused(f"{name}: replicate count or seed mismatch")
        iv = res["intervals"]
        res["classification"] = {k: TC.classify(iv[k]["lo90"], iv[k]["hi90"], P["margins"][mk]) for k, mk in
                                 (("relative_rmse", "rmse_relative"), ("abs_prb_diff", "prb_absolute"),
                                  ("abs_vei_diff_pp", "vei_pp"), ("cod_diff_pp", "cod_pp"))}
        res["noninferior_relative_rmse_one_sided95"] = bool(iv["relative_rmse"]["upper_one_sided95"] < P["margins"]["rmse_relative"])
        by_c[j["contrast"]]["results"][j["cluster"]] = res
    contrasts = [by_c[c["contrast"]] for c in plan["contrasts"]]
    for c in contrasts:
        if c["status"] == "planned":
            if set(c["results"]) != set(CLUSTERS):
                raise Refused(f"{c['contrast']}: missing cluster results")
            c["status"] = "estimated"
    holm_families = {}
    for fam_role, key, m_planned in (("A6_family", "holm_p_relative_rmse_A6", len(P["surrogate"])),
                                     ("secondary", "holm_p_relative_rmse_A2_A5", 4)):
        # Holm per cluster type (freeze clarification 1: A2-A5 together; A6 across rho)
        fam = [c for c in contrasts if c["role"] == fam_role and c["status"] == "estimated"]
        holm_families[fam_role] = dict(m_planned=m_planned, m_used=len(fam), members=[c["contrast"] for c in fam])
        for cl in CLUSTERS:
            if fam:
                for c, p in zip(fam, TC.holm([c["results"][cl]["intervals"]["relative_rmse"]["p_two_sided"] for c in fam])):
                    c["results"][cl][key] = p
    code_sha, _ = code_sha256()
    prepared = json.load(open(os.path.join(pth["prep"], "PREPARED.json")))
    docs = {"contrasts.json": dict(schema="track_p_contrasts/1", **ident, primary=plan["primary"], reps=plan["reps"],
                                   margins=plan["margins"], contrasts=contrasts, holm_families=holm_families,
                                   note="fixed-fit paired cluster bootstrap conditional on the frozen selection; "
                                        "percentile intervals and percentile-bootstrap p-values"),
            "eval_summary.json": dict(schema="track_p_eval_summary/1", **ident, evaluate_code_sha256=code_sha,
                                      SEALED_sha256=plan["SEALED_sha256"], labels_E_sha256=plan["labels_E_sha256"],
                                      prepared_artifacts=prepared["artifacts"], boot_job_sha256=job_hashes,
                                      gates=dict(sealed_verified=True, anchor_verified=True, bank_revalidated=True,
                                                 M_rematch_reproduced=True, V_metrics_reproduced=True,
                                                 all_boot_jobs_present_once=True),
                                      n_contrasts_estimated=sum(c["status"] == "estimated" for c in contrasts),
                                      n_contrasts_not_estimable=sum(c["status"] != "estimated" for c in contrasts))}
    tmp = make_tmp_dir(pth["ev"], "final")
    arts = {}
    for name, doc in docs.items():
        b = canonical_json_bytes(doc)
        with open(os.path.join(tmp, name), "xb") as fh:
            fh.write(b)
        arts[name] = sha256_bytes(b)
    with open(os.path.join(tmp, "EVAL_DONE.json"), "xb") as fh:
        fh.write(canonical_json_bytes(dict(schema="track_p_eval_done/1", **ident, artifacts=arts)))
    publish_dir(tmp, pth["final"])
    verify_done(pth["final"], "EVAL_DONE.json", FINAL_FILES)
    _aggregate(pth, agg, run_id, origin, seed, ident)
    log(json.dumps(dict(status="evaluated", dir=pth["final"], n_contrasts=len(contrasts),
                        n_estimated=docs["eval_summary.json"]["n_contrasts_estimated"])))
    return pth["final"]


def _aggregate(pth, agg, run_id, origin, seed, ident):
    """Aggregates only (no row-level data, no maps, no bootstrap inputs). Identical bytes or refuse."""
    d = os.path.join(agg, f"run={run_id}", f"origin={origin}", f"seed={seed}", "evaluation")
    os.makedirs(d, exist_ok=True)
    em = json.load(open(os.path.join(pth["prep"], "e_metrics.json")))
    flat = [dict(id=r_["id"], form=r_["form"], family=r_["family"], E_status=r_["E_status"], selected_in=";".join(r_["selected_in"]),
                 **{f"E_{k}": (r_.get("E") or {}).get(k) for k in ("rmse", "beta", "prb", "vei", "vei_lo", "vei_hi", "vei_status",
                                                                     "cod", "prd", "median_ratio", "delta_nl", "G", "displacement")})
            for r_ in em["candidates"]]
    items = [("e_metrics.json", open(os.path.join(pth["prep"], "e_metrics.json"), "rb").read())]
    items += [(n, open(os.path.join(pth["final"], n), "rb").read()) for n in FINAL_FILES + ("EVAL_DONE.json",)]
    items.append(("e_metrics.csv", pd.DataFrame(flat).to_csv(index=False).encode()))
    if ident["technical_smoke"]:
        items.append(("NOT_FOR_ANALYSIS.txt", b"technical smoke (<=20 trees): pipeline check only, not for analysis\n"))
    for name, b in items:
        p = os.path.join(d, name)
        if os.path.exists(p):
            if open(p, "rb").read() != b:
                raise Refused(f"aggregate {p} exists with different bytes; never overwritten")
            continue
        with open(p, "xb") as fh:
            fh.write(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=["prepare", "boot", "gather"])
    for a in ("--orig-root", "--protocol", "--run-id", "--origin", "--priv-root", "--agg-out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--technical-smoke", action="store_true")
    ap.add_argument("--task-index", type=int, default=None)
    A = ap.parse_args(argv)
    mode = "technical_smoke" if A.technical_smoke else "substantive"
    priv = resolve_private_root(A.priv_root)
    from tp_freeze import require_numeric_env
    print(json.dumps(dict(numeric_env=require_numeric_env())))
    resolve_existing_dir(A.orig_root, "ORIG_ROOT")                     # mandatory for every step
    kw = dict(protocol=os.path.realpath(A.protocol), run_id=A.run_id, origin=A.origin, seed=A.seed, priv_root=priv, mode=mode,
              agg_out=os.path.realpath(A.agg_out))
    if A.step == "prepare":
        from tp_data import OrigRoot
        run_prepare(orig=OrigRoot(os.path.realpath(A.orig_root)), **kw)
    elif A.step == "boot":
        if A.task_index is None:
            raise Refused("boot requires --task-index")
        run_boot(task_index=A.task_index, **kw)
    else:
        run_gather(**kw)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        sys.exit(3)

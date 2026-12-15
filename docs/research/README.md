# Research closure packages: status labels (2026-12-15)

The files in this folder come from two externally prepared packages, integrated verbatim (commits `ed76271`, `234a1b1`). Wording corrections were applied afterwards in a separate commit and are marked "correction 2026-12-15".

| Label | Meaning | Applies to |
|---|---|---|
| **Independently checked (mathematics)** | Derivations re-done by hand | Stage I N1–N8 ([review](../reviews/2026-12-14_review_of_closure_proposals.md) §2.1); Stage II S1–S6, i.e. Gaussian PRB reference, signed cross-fit polarization, finite-basis frontier, third-moment pseudo-outcome, drift decomposition ([execution record](../../research/closure_stage2_execution_2026-12-15/README.md)) |
| **Independently checked (implementation)** | Test suites rerun in the original project environment (Python 3.9.19, numpy 1.26.4, scikit-learn 1.6.1) | Stage I (413 + 72 assertions); Stage II (549 assertions); approved-VEI code against the official IAAO worked example (R6 and R7, 90% CI) |
| **Executed verification (canonical CCAO arrays)** | Run on the authors' frozen prediction arrays; aggregates committed | dCor, N1 affine law, N8 PRB decomposition (2026-12-14 review); W01 approved-VEI audit of 336 arrays, PRB mechanism, shape polarization, transfer, row lineage (2026-12-15) |
| **Provisional** | Proposals not executed or not signed off | EXECUTION_PROTOCOL.md (v0.2), CLOSURE_STAGE2_EXECUTION.md (v0.3), `track_p_proposal.json`, release/manuscript registers, candidate LaTeX, literature positioning |

None of this certifies novelty or priority. Exposed cohorts (2023–24 held-out, 2025) are not fresh confirmation. Literature: the Hou (2026) official Maxwell listing was reported as verified by an external reviewer; this repository's own search found the paper but not that URL.

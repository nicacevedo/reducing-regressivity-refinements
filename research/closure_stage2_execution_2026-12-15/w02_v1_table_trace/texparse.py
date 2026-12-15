"""Parse the numeric cells of the v1 (arXiv 2611.27009v1) LaTeX tables.

Read-only on the source. Returns, per table label, the list of body rows as lists of raw cell strings,
exactly as they appear in the v1 source (after joining continuation lines).
"""
import os
from __future__ import annotations

import re
from pathlib import Path

SRC = Path(os.environ["V1_SOURCE_DIR"])  # extracted arXiv 2611.27009v1 source

# Order of appearance of \caption in the v1 source = LaTeX table number.
TABLE_ORDER = [
    "tab:assessment_metrics_summary", "tab:ccao_baseline_results", "tab:ccao_samples", "tab:feature_groups",
    "tab:path_anchor_frozen", "tab:cv_selected_comparison", "tab:joint_posthoc_comparison",
    "tab:external_summary", "tab:rho_zero_control", "tab:ccao_baseline_complementary", "tab:fold_structure",
    "tab:candidate_region_rule", "tab:candidate_region_points", "tab:cv_selection_rules", "tab:cv_selection_ci",
    "tab:centered_spread", "tab:matched_beta", "tab:matched_beta_ext", "tab:smearing_matched_beta",
    "tab:level_cv_selected", "tab:townships", "tab:external_baselines", "tab:external_full",
    "tab:external_selected_full",
]
TABLE_NUMBER = {lab: i + 1 for i, lab in enumerate(TABLE_ORDER)}


def _full_source() -> str:
    main = (SRC / "main.tex").read_text()
    # inline \input{tables/...}
    def rep(m):
        return (SRC / (m.group(1) if m.group(1).endswith(".tex") else m.group(1) + ".tex")).read_text()
    return re.sub(r"\\input\{(tables/[^}]+)\}", rep, main)


def table_block(label: str) -> str:
    src = _full_source()
    i = src.index(r"\label{" + label + "}")
    if label == "tab:external_selected_full":
        j0 = src.rindex(r"\begin{longtable}", 0, i)
        j1 = src.index(r"\end{longtable}", i)
        block = src[j0:j1]
        return block[block.index(r"\endhead") + len(r"\endhead"):]
    j0 = src.rindex(r"\begin{table}", 0, i)
    j1 = src.index(r"\end{table}", i)
    return src[j0:j1]


def tabular_body(label: str) -> str:
    block = table_block(label)
    if label == "tab:external_selected_full":
        return block
    m = re.search(r"\\begin\{(tabularx?|tabular)\}", block)
    start = m.end()
    end = block.index(r"\end{" + m.group(1) + "}")
    body = block[start:end]
    # drop the column spec: balanced braces right after \begin{tabular}
    def skip_group(s, k):
        while s[k].isspace():
            k += 1
        if s[k] != "{":
            return k
        depth = 0
        for p in range(k, len(s)):
            if s[p] == "{":
                depth += 1
            elif s[p] == "}":
                depth -= 1
                if depth == 0:
                    return p + 1
        raise ValueError
    k = 0
    if m.group(1) == "tabularx":
        k = skip_group(body, k)   # width
    k = skip_group(body, k)       # colspec
    return body[k:]


RULE_RE = re.compile(r"^(\s*(\\toprule|\\midrule(\[[^\]]*\])?|\\bottomrule|\\cmidrule(\([a-z]*\))?\{[^}]*\}|"
                     r"\\addlinespace(\[[^\]]*\])?|\\hline|\\endfirsthead|\\endhead))+")


def split_cells(row: str) -> list[str]:
    cells, depth, cur = [], 0, ""
    for ch_i, ch in enumerate(row):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "&" and depth == 0 and (ch_i == 0 or row[ch_i - 1] != "\\"):
            cells.append(cur)
            cur = ""
        else:
            cur += ch
    cells.append(cur)
    return [c.strip() for c in cells]


def body_rows(label: str) -> list[list[str]]:
    body = tabular_body(label)
    body = re.sub(r"(?<!\\)%[^\n]*", "", body)
    body = body.replace("\n", " ")
    raw_rows = re.split(r"\\\\(?:\[[^\]]*\])?", body)
    out = []
    for r in raw_rows:
        r = r.strip()
        while True:
            r2 = RULE_RE.sub("", r).strip()
            if r2 == r:
                break
            r = r2
        if not r or "&" not in r:
            continue
        out.append(split_cells(r))
    return out


NUM_RE = re.compile(r"[+-]?\d[\d,]*(?:\.\d+)?(?:e[+-]?\d+)?")


def clean(cell: str) -> str:
    s = cell
    s = s.replace("--", " to ")
    s = s.replace("$-$", "-").replace("$+$", "+").replace("\\,", " ").replace("\\%", "%")
    s = re.sub(r"\^\{\\ddagger\}", "", s)
    s = re.sub(r"\^\{a\}", "", s)
    s = re.sub(r"\\(textbf|mathbf|jointchange|jointgain|jointbest|jointloss|verb)\b", "", s)
    s = s.replace("\\$", "$")
    s = s.replace("{", "").replace("}", "")
    s = s.replace("$", "")
    return s.strip()


def numbers(cell: str) -> list[tuple[str, float, int]]:
    """All numeric tokens in a cell: (token, value, decimals). Sci-notation decimals are mantissa decimals."""
    s = clean(cell)
    out = []
    for m in NUM_RE.finditer(s):
        tok = m.group(0)
        mant = tok.split("e")[0]
        dec = len(mant.split(".")[1]) if "." in mant else 0
        out.append((tok, float(tok.replace(",", "")), dec))
    return out


if __name__ == "__main__":
    import sys
    labs = sys.argv[1:] or TABLE_ORDER
    for lab in labs:
        print("=====", TABLE_NUMBER[lab], lab)
        for r in body_rows(lab):
            print(" | ".join(r)[:260])

# Theory and aggregate checks for the v2 additions (2026-12-15)

`check_theory.py` (output in `check_theory_output.txt`) runs exact checks on uniform finite populations (synthetic; not CCAO evidence). It covers:

- **Information-set correction frontier.**
  - Attainment.
  - **Minimality:** 6,000 random I-measurable competitors with the same covariance all have risk ≥ the frontier.
  - The nested tower identity and the information premium.
- **Surrogate weighted optimum.** f_w − m = ρ(2av + κ₃)/(1 + ρ(a² + v)).
- **Weighted score sufficiency.**
- **Frozen M-rematch transfer identity.**
- **Direction–covariance–level risk decomposition.** Both orderings sum exactly to R(f) − R(g). Their direction terms differ (up to 0.25 here), so the split is order-dependent: report both orderings, or the average of the two.

The external delivery's `verify_geometry.py` checks these identities only at the minimizer. This script also checks minimality and the conditional-moment formula.

`joint_township_check.py` independently reproduces (in Python) the editorial ECMAScript joint local diagnostic at `research/v2_completion_delta_2026-12-15/`. Output: `joint_township_check_output.txt`.

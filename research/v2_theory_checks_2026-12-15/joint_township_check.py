"""Independent Python reproduction of the joint township diagnostic (exact pairing with custom-zero,
same township and n, n >= 100): lower |PRB|; non-increasing COD; non-increasing log-RMSE."""
import sys
import pandas as pd
T = pd.read_csv(sys.argv[1])
rows = []
for e in ("heldout", "forward_2025"):
    t = T[T.evaluation == e]; b = t[t.config == "custom-zero"].set_index("township"); keep = b.index[b.n >= 100]
    for c in ("Direct 1.677", "Direct 2.223", "Surrogate 0.409", "Surrogate 0.954", "Direct 7.906", "C-posthoc 1.0273"):
        x = t[t.config == c].set_index("township").loc[keep]; bb = b.loc[keep]; assert (x.n == bb.n).all()
        prb = x.PRB.abs() < bb.PRB.abs(); cod = x.COD <= bb.COD; acc = x.rmse <= bb.rmse
        rows.append(dict(cohort=e, config=c, n=len(keep), prb=int(prb.sum()), all3=int((prb & cod & acc).sum()),
                         prb_cod_up=int((prb & ~cod).sum()), prb_and_cod=int((prb & cod).sum())))
R = pd.DataFrame(rows); print(R.to_string(index=False))

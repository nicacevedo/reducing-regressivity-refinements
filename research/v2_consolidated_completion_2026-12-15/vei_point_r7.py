"""Fast R7 point estimator for paired bootstrap; not Step 6 CI. Stable ties use occurrence position."""
import numpy as np

def vei_point_r7(r, m, V):
    r, V = np.asarray(r, dtype=float), np.asarray(V, dtype=float)
    if (r.ndim != 1 or V.shape != r.shape or not np.isfinite(r).all()
            or not np.isfinite(V).all() or np.any(r <= 0) or np.any(V <= 0)
            or not np.isfinite(m) or m <= 0 or len(r) < 20):
        raise ValueError('aligned positive finite sample of at least 20 required')
    n = len(r)
    q = 2 if n <= 50 else 4 if n <= 500 else 10
    order = np.argsort(V, kind='stable')
    low_end = (q + n - 1) // q
    high_start = (q + (q - 1) * (n - 1)) // q
    return float(100 * (np.median(r[order[high_start:]]) - np.median(r[order[:low_end]])) / m)

"""Fast vectorised REML (Fisher scoring, common tau2) Wald test of a categorical moderator, for many relabellings of one analysis at once.
QM = sum_g S1_g (mu_g - mubar)^2, with weights w=1/(v+tau2); p = chi2.sf(QM, g-1). tau2=0 gives the fixed-effect Q-between."""
import numpy as np
from scipy.stats import chi2

def _stats(y, v, OH, tau2):
    w = 1.0 / (v[None, :] + tau2[:, None])                       # (R,k)
    S1 = np.einsum("rk,rkg->rg", w, OH)
    mu = np.einsum("rk,rkg->rg", w * y[None, :], OH) / S1        # weighted group means (all groups nonempty)
    return w, S1, mu

def qm_p(y, v, codes, tau2):
    """p-value of the moderator Wald test for fixed tau2 per row. codes: (R,k) ints."""
    g = int(codes.max()) + 1
    OH = (codes[:, :, None] == np.arange(g)[None, None, :]).astype(float)
    w, S1, mu = _stats(y, v, OH, tau2)
    mubar = (S1 * mu).sum(1) / S1.sum(1)
    qm = (S1 * (mu - mubar[:, None]) ** 2).sum(1)
    return chi2.sf(qm, g - 1)

def reml_tau2(y, v, codes, maxiter=100, tol=1e-10):
    """Fisher scoring for REML tau2 (truncated at 0) for each row of codes. Returns tau2, converged(bool)."""
    R, k = codes.shape; g = int(codes.max()) + 1
    OH = (codes[:, :, None] == np.arange(g)[None, None, :]).astype(float)
    # start: method-of-moments-like value from the fixed-effect fit (metafor starts from a moment estimator)
    w0, S10, mu0 = _stats(y, v, OH, np.zeros(R))
    Q = np.einsum("rk,rk->r", w0, (y[None, :] - np.einsum("rkg,rg->rk", OH, mu0)) ** 2)
    trP0 = w0.sum(1) - (np.einsum("rk,rkg->rg", w0 ** 2, OH) / S10).sum(1)
    tau2 = np.maximum(0.0, (Q - (k - g)) / np.maximum(trP0, 1e-300))
    conv = np.zeros(R, bool)
    for _ in range(maxiter):
        w, S1, mu = _stats(y, v, OH, tau2)
        S2 = np.einsum("rk,rkg->rg", w ** 2, OH); S3 = np.einsum("rk,rkg->rg", w ** 3, OH)
        res = y[None, :] - np.einsum("rkg,rg->rk", OH, mu)
        trP = w.sum(1) - (S2 / S1).sum(1)
        trPP = (w ** 2).sum(1) - 2 * (S3 / S1).sum(1) + ((S2 / S1) ** 2).sum(1)
        score = ((w * res) ** 2).sum(1) - trP
        step = score / np.maximum(trPP, 1e-300)
        new = tau2 + step
        adj = np.ones(R)
        for _h in range(30):                                      # step halving while negative (metafor behaviour)
            neg = new < 0
            if not neg.any(): break
            adj = np.where(neg, adj / 2, adj); new = tau2 + adj * step
        new = np.maximum(new, 0.0)
        delta = np.abs(new - tau2)
        done = (delta < tol) | ((new == 0) & (score <= 0))
        conv |= done; tau2 = np.where(conv, np.where(done, new, tau2), new)
        if conv.all(): break
    return tau2, conv

def test_p(y, v, codes):
    """returns p_REML, p_FE, converged for each row of codes."""
    tau2, conv = reml_tau2(y, v, codes)
    return qm_p(y, v, codes, tau2), qm_p(y, v, codes, np.zeros(len(codes))), conv, tau2

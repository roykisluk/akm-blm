# FE + HO + HE on a fixed SimBipartite draw (usage as in pytwoway/tests/test_fe_cre.py).
# Exits non-zero if the decomposition moves; these numbers were identical on the old and latest stacks.
import warnings; warnings.filterwarnings('ignore')
import numpy as np, bipartitepandas as bpd, pytwoway as tw
EXPECTED = {'var(y)': 2.260781, 'var(eps)_fe': 0.546135, 'var(eps)_ho': 1.01504, 'var(eps)_he': 0.98751,
            'var(psi)_fe': 0.655545, 'var(psi)_ho': 0.649007, 'var(psi)_he': 0.64507,
            'cov(psi, alpha)_fe': 0.28046, 'cov(psi, alpha)_ho': 0.282939, 'cov(psi, alpha)_he': 0.287155}
a = bpd.SimBipartite(bpd.sim_params({'n_workers': 5000})).simulate(np.random.default_rng(1234))
b = bpd.BipartiteDataFrame(a, log=False).clean(bpd.clean_params({'connectedness': 'leave_out_observation', 'verbose': False})).collapse()
fe = tw.FEEstimator(b, tw.fe_params({'he': True, 'ncore': 1}))
fe.fit(np.random.default_rng(1234))
print('rows', len(b))
for k, v in fe.summary.items(): print(k, round(float(v), 6))
assert len(b) == 14814, 'row count changed'
bad = {k: (round(float(fe.summary[k]), 6), v) for k, v in EXPECTED.items() if abs(float(fe.summary[k]) - v) > 1e-5}
assert not bad, f'decomposition moved (got, expected): {bad}'
print('FE CHECK PASS')

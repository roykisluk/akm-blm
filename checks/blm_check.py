# BLM (Bonhomme, Lamadon and Manresa 2019) self-check on simulated data, from Roy Kisluk's BLM work.
# SimBLM with well-separated worker types (nl=3, nk=4, 16,000 movers). The fit must recover the true A1
# (types matched by assignment, max |error| < 0.05) and reach at least the movers' likelihood of the true parameters.
# Expected on both stacks: A1 max |error| 0.0124; movers lik fitted 0.152453 vs truth 0.149208.
import time
import warnings

import numpy as np
import pytwoway as tw
from scipy.optimize import linear_sum_assignment

warnings.filterwarnings('ignore')


def selfcheck():
    rng = np.random.default_rng(1234)
    sim = tw.SimBLM(tw.sim_blm_params({'nl': 3, 'nk': 4, 'mmult': 100, 'smult': 100, 'a1_sig': 1.5, 'a2_sig': 1.5,
                                       's1_low': 0.1, 's1_high': 0.2, 's2_low': 0.1, 's2_high': 0.2,
                                       'strictly_monotone_a': True}))
    data, truth = sim.simulate(return_parameters=True, rng=rng)
    jdata, sdata = data['jdata'], data['sdata']
    nl, nk = sim.params['nl'], sim.params['nk']
    t = time.time()
    est = tw.BLMEstimator(tw.blm_params({'nl': nl, 'nk': nk, 'verbose': 0}))
    est.fit(jdata=jdata, sdata=sdata, n_init=8, n_best=3, ncore=1, rng=rng)
    m = est.model
    # Types are identified only up to relabelling: match each true type to its nearest estimated one.
    o_t, o_e = linear_sum_assignment(((truth['A1'][:, None, :] - m.A1[None, :, :]) ** 2).sum(axis=2))
    err = np.abs(truth['A1'][o_t] - m.A1[o_e]).max()
    tm = tw.BLMModel(tw.blm_params({'nl': nl, 'nk': nk, 'verbose': 0, 'n_iters_movers': 1,
                                    'update_a': False, 'update_s': False, 'update_pk1': False}), rng=rng)
    for k in ['A1', 'A2', 'S1', 'S2', 'pk1']:
        setattr(tm, k, truth[k].copy())
    tm.fit_movers(jdata)
    print(f'movers {len(jdata):,} stayers {len(sdata):,}; fit {time.time() - t:.0f}s')
    print(f'A1 max |error| {err:.4f}; movers lik fitted {m.lik1:.6f} vs truth {tm.lik1:.6f}')
    assert err < 0.05, 'BLM did not recover A1'
    assert m.lik1 >= tm.lik1 - 1e-6, 'fit stopped below the likelihood of the true parameters'
    print('SELFCHECK PASS')


if __name__ == '__main__':
    selfcheck()

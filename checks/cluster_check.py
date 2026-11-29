# CDF + KMeans clustering, then a second call on the result, for each stayers_movers setting.
# Exits non-zero on any error. Class labels may be permuted between scikit-learn versions; sizes match.
import warnings; warnings.filterwarnings('ignore')
import numpy as np, bipartitepandas as bpd
for SM in [None, 'stayers', 'movers']:
    sim = bpd.SimBipartite(bpd.sim_params({'nk': 10})).simulate(np.random.default_rng(2345))
    bdf = bpd.BipartiteDataFrame(sim[['i', 'j', 'y', 't']]).clean(bpd.clean_params({'connectedness': None, 'verbose': False}))
    cp = lambda: bpd.cluster_params({'measures': bpd.measures.CDFs(), 'grouping': bpd.grouping.KMeans(n_clusters=10), 'is_sorted': True, 'copy': False, 'stayers_movers': SM})
    bdf = bdf.cluster(cp(), np.random.default_rng(1)); print(SM, 'first cluster OK', bdf['g'].dtype, sorted(np.bincount(bdf['g'].dropna().astype(int)).tolist()))
    bdf = bdf.cluster(cp(), np.random.default_rng(1)); print(SM, 'second cluster OK')
print('CLUSTER CHECK PASS')

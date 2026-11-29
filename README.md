# akm-blm

[pytwoway](https://github.com/tlamadon/pytwoway) and
[bipartitepandas](https://github.com/tlamadon/bipartitepandas), patched so that one copy runs on
**both** an old package stack (Python 3.11, numpy 1.26, pandas 2.1, scipy 1.11) and the latest one
(Python 3.13, numpy 2.5, pandas 3.1, scipy 1.18).

Despite the name, this repo holds all of pytwoway, not only AKM and BLM: also CRE, Sorkin,
Borovičková–Shimer, attrition and the Monte Carlo tools, plus all of bipartitepandas.

## Why

The original packages have not been updated since 2022 and break on current numpy, scipy and pandas
(`np.bool8`, scipy's `tol` → `rtol`, pandas 3 dtype rules). In February 2026,
[MImmesberger](https://github.com/MImmesberger) modernized both
([pytwoway fork](https://github.com/MImmesberger/pytwoway),
[bipartitepandas fork](https://github.com/MImmesberger/bipartitepandas)), but only for Python ≥ 3.13,
numpy ≥ 2 and scipy ≥ 1.14. This repo starts from those forks and adds a small patch so the same code
also works on the old stack.

There is no PyPI release: the package names belong to the original authors. Install from this repo.

## Install

```
uv pip install "bipartitepandas @ git+https://github.com/roykisluk/akm-blm.git#subdirectory=bipartitepandas" "pytwoway @ git+https://github.com/roykisluk/akm-blm.git#subdirectory=pytwoway"
```

(With plain pip, drop the `uv`.) pytwoway depends on this repo's bipartitepandas, so installing
pytwoway alone also works. Use these URLs exactly: the original bipartitepandas, or the fork's, brings
back the pandas 3 bug fixed here.

## What changed

Base: the two forks, imported with full history by `git subtree` (pytwoway at
[`f8cac44`](https://github.com/MImmesberger/pytwoway/commit/f8cac44cb64c2b63a66b3ffcfd5428d4d3210654),
bipartitepandas at
[`f82f19d`](https://github.com/MImmesberger/bipartitepandas/commit/f82f19d92203c5bf413c3726bac6c0177bd9a4b8)).
On top of them, all pure Python:

pytwoway
1. `simblm.py`, `simdblm.py`: drop `groupby.apply(..., include_groups=False)` (6 places). pandas 2.1
   doesn't have it, and it is already the default in pandas 3.
2. `fe.py`, `fecontrol.py`: pass the solver tolerance as `rtol=` or `tol=`, whichever the installed
   scipy accepts (scipy < 1.12 has only `tol`, scipy ≥ 1.14 only `rtol`). Also covers the `cg`/`gmres`
   calls the fork missed.
3. `fe.py`: `Pii[i] = np.asarray(...).item()`. numpy 2.5 refuses a size-1 array as an element
   (exact-leverage HE path).
4. `pyproject.toml`: `requires-python >= 3.11`, `numpy >= 1.26`, `pandas >= 2.1`, `numba >= 0.59`,
   `scipy >= 1.11`; bipartitepandas comes from this repo.

bipartitepandas

5. `bipartitebase.py`: `frame.loc[:, col] = ...` → `frame[col] = ...` (3 places). pandas 3 won't change
   a column's dtype through `.loc`; this broke string IDs and `cluster(stayers_movers='stayers')`.
6. `pyproject.toml`: `requires-python >= 3.11`, `scikit-learn >= 1.2.2`, drop `pyarrow` (declared,
   never imported; only one test fixture needs it).

Both
7. Fixed versions, `pytwoway 0.3.21+akmblm.1` and `bipartitepandas 1.1.12+akmblm.1`, instead of
   versions from git tags, which don't work for a package in a subfolder.
8. Removed the forks' pixi, conda and CI files; CI for both packages lives in
   [`.github/workflows/tests.yml`](.github/workflows/tests.yml).

## Tested stacks

CI runs both on every push:

| | old | latest |
|---|---|---|
| Python | 3.11 | 3.13 |
| versions | [`checks/old-stack-pins.txt`](checks/old-stack-pins.txt): numpy 1.26.4, scipy 1.11.4, pandas 2.1.4, numba 0.59.0, scikit-learn 1.2.2, statsmodels 0.14.0, pyamg 5.0.1 | newest of everything |

Each job runs the bipartitepandas tests, the pytwoway tests, and three checks that must give the same
numbers on both stacks:
- [`checks/fe_check.py`](checks/fe_check.py): FE, homoskedastic and heteroskedastic (KSS) variance
  decompositions on a fixed simulated sample; fails if any number moves by more than 1e-5.
- [`checks/cluster_check.py`](checks/cluster_check.py): CDF + KMeans clustering, twice in a row, for
  `stayers_movers` = `None`, `'stayers'` and `'movers'`. KMeans labels may come out permuted between
  scikit-learn versions (same class sizes).
- [`checks/blm_check.py`](checks/blm_check.py): BLM on simulated data with well-separated worker types;
  must recover the true A1 (max error < 0.05) and reach the movers' likelihood at the true parameters.

Not tested: Windows, macOS (in CI). Both stacks were run by hand on an Apple-silicon Mac (2026-11-29): all three checks pass with the same numbers.

## Known test failures

Six pytwoway tests fail on both stacks. They failed with the original pytwoway 0.3.21 on old packages
too, by the same amounts to 6 decimals, so this is not a regression. They are marked as expected
failures in [`pytwoway/tests/conftest.py`](pytwoway/tests/conftest.py):

| test | misses its tolerance by |
|---|---|
| `test_fe_controls.py::test_fe_estimator_full_var_uncollapsed` | 0.041103 |
| `test_fe_controls.py::test_fe_estimator_full_var_collapsed` | 0.024510 |
| `test_fe_controls.py::test_fe_estimator_full_Q` | 0.133169 |
| `test_fe_cre.py::test_fe_estimator_full_var_uncollapsed` | 0.038312 |
| `test_fe_cre.py::test_fe_estimator_full_approx_analytical_non_collapsed` | 0.012472 |
| `test_fe_cre.py::test_fe_estimator_full_approx_analytical_collapsed` | 0.005801 |

One more, `test_montecarlo.py::test_monte_carlo`, sits right on its threshold (`psi_diff_cre` 0.035555
vs < 0.035 on the latest stack; on the old stack it passes alone but can miss inside a full run). It is
marked as allowed to fail, not as expected to fail.

The `stayers_movers='stayers'` clustering gives different class sizes on scikit-learn 1.2 and 1.9
(`None` and `'movers'` give the same sizes). That is a scikit-learn KMeans change, not this patch.

## Not fixed

- BLM fails when a firm-class pair has no movers (`np.bincount` without `minlength` in `blm.py`).
  Check your class pairs before fitting.
- bipartitepandas still uses `inplace=` and `copy=` in many places: thousands of pandas 4
  deprecation warnings. They are not errors yet.
- `igraph` and `pyamg` are still imported at the top level, so they are needed even for BLM.
- The fork adds `1e-12 * I` to every QP matrix in `constraints.py`. It fixes the BLM `ProblemError`
  on current qpsolvers, but means results are not bit-identical to 0.3.21.

## Credits and license

pytwoway and bipartitepandas are by Thibaut Lamadon and Adam Oppenheimer
([tlamadon/pytwoway](https://github.com/tlamadon/pytwoway),
[tlamadon/bipartitepandas](https://github.com/tlamadon/bipartitepandas)), modernized in 2026 by
[MImmesberger](https://github.com/MImmesberger). Both are MIT-licensed; their licenses are kept in
[`pytwoway/LICENSE`](pytwoway/LICENSE) and [`bipartitepandas/LICENSE`](bipartitepandas/LICENSE).
The changes in this repo are under the same license, in the top-level [`LICENSE`](LICENSE).

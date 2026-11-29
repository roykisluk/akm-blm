# Tests that already failed with the original pytwoway 0.3.21 on old packages, by the same amounts (to 6 dp).
# strict=True: if one starts passing, the suite fails, so this list stays honest.
import pytest

KNOWN_FAILURES = {
    'test_fe_controls.py::test_fe_estimator_full_var_uncollapsed': 'misses tolerance by 0.041103',
    'test_fe_controls.py::test_fe_estimator_full_var_collapsed': 'misses tolerance by 0.024510',
    'test_fe_controls.py::test_fe_estimator_full_Q': 'misses tolerance by 0.133169',
    'test_fe_cre.py::test_fe_estimator_full_var_uncollapsed': 'misses tolerance by 0.038312',
    'test_fe_cre.py::test_fe_estimator_full_approx_analytical_non_collapsed': 'misses tolerance by 0.012472',
    'test_fe_cre.py::test_fe_estimator_full_approx_analytical_collapsed': 'misses tolerance by 0.005801',
}


def pytest_collection_modifyitems(items):
    for item in items:
        reason = KNOWN_FAILURES.get(item.nodeid.split('tests/')[-1])
        if reason:
            item.add_marker(pytest.mark.xfail(strict=True, reason=f'fails in upstream 0.3.21 too: {reason}'))
        if item.nodeid.endswith('test_montecarlo.py::test_monte_carlo'):
            # Sits on its threshold: 0.035555 vs < 0.035 on the latest stack; on the old one it passes alone but can miss in a full run.
            item.add_marker(pytest.mark.xfail(strict=False, reason='psi_diff_cre sits at its 0.035 threshold'))

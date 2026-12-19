GitHub Actions run 4190: workflow pod (.github/workflows/pod.yml), job checks, on the pull request from story/STR-0
into batch/adopt. Conclusion: failure. Saved from GitHub on 2026-12-18.

$ checks/test
....F.F........                                                          [100%]
=========================== short test summary info ============================
FAILED tests/test_orders.py::test_total_counts_quantity - assert 450 == 900
FAILED tests/test_orders.py::test_pickup_day_limit - AssertionError: assert 500 == 400
2 failed, 13 passed in 2.04s

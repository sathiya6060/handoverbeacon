# Contributing

- Synthetic data only. Never paste real logs, customer data or secrets
  into issues, PRs or examples. Replace every real value with a fake one.
- Run tests: `python3 tests/masking_test.py`
- Run eval checks: `python3 evals/check_evals.py` and
  `python3 evals/run_evals.py`
- Run link check: `python3 tests/check_links.py`
- New failure pattern? Open a pattern-request issue with 3–10 synthetic
  log lines and the expected output, then add the example + expected
  output in `examples/` in the same PR.
- Masking patterns live only in `skills/log-rca/masking-rules.md`.
- Update `CHANGELOG.md` in every PR that changes behaviour.

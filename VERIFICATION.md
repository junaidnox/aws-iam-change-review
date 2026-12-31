# Local verification

## 31 December 2026

All 6 tests passed locally with Python 3.12.16 on Linux. The synthetic replay matched `expected.json` byte for byte. The new tests cover missing and invalid event IDs, including two identical rows with no usable identifier.

```sh
python -m unittest -v
python review.py sample.json > actual.json
diff -u expected.json actual.json
```

## Earlier baseline

The scan below predates the event ID checks. Python 3.12.16 on Windows ran 4 tests. Bandit 1.8.6 reported zero medium or high severity findings across 2 Python files. The scan covers the Python sources listed below. Cloud configuration and live permissions require separate validation.

```text
test_conflicting_duplicate (test_review.Review.test_conflicting_duplicate) ... ok
test_other_source (test_review.Review.test_other_source) ... ok
test_out_of_order_and_duplicate (test_review.Review.test_out_of_order_and_duplicate) ... ok
test_redacted_parameters (test_review.Review.test_redacted_parameters) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

## Reproduce the scan

```sh
python -m pip install bandit==1.8.6
python -m bandit -ll review.py test_review.py
```

# Local verification

Python 3.12.16 on Windows ran 4 tests. Bandit 1.8.6 reported zero medium or high severity findings across 2 Python files. The scan covers the Python sources listed below. Cloud configuration and live permissions require separate validation.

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

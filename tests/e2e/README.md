# E2E Tests

Run the W2 scenario checks directly:

```bash
python3 -m pytest tests/e2e/scenario1_book_query.py -q
python3 -m pytest tests/e2e/scenario2_diagnose.py -q
```

`scenario1_book_query.py` validates the business path contract expected from
`agent-harness -> productpage-agent -> business-gateway -> reviews-agent`.
`scenario2_diagnose.py` validates the SRE diagnosis shape and traffic-change
confirmation envelope.

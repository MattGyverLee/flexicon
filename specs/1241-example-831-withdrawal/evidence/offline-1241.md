# Offline evidence: #1241 (ExampleOperations #831 withdrawal message)

## Command

```text
python3 -m unittest tests.test_issue1241_example_831_withdrawal_offline -q
```

(`pytest` / `clr` unavailable on this Linux VM; issue831 behaviour tests run in CI on Windows.)

## Result

- `run_mode`: offline (no LCM)
- PASS: 1/1 (`TestIssue1241Example831WithdrawalOffline`)

## Live LCM

N/A per lex-lead ruling (warning string only).
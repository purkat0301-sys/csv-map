# How csv-map was checked

- All five shipped presets load, and `sniff` on `examples/bank.csv` ranks `generic-bank` first with six renamed columns (`Date`, `Narration`, `Withdrawal`, `Deposit`, `Balance`, `Reference`). That output is replayed in CI.
- `apply` writes a file whose header uses the canonical names and whose first date cell is unchanged (`2026-11-02`). `check --require date,debit` passes on the result; a missing required name fails.
- 9 tests on Python 3.10-3.13.

The presets are aliases for published header names, not a test that a live Stripe, PayPal or Gumroad export still uses them.

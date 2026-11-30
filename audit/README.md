# Independent full-census audit

The committed [report](full_census_numpy.json) was produced by
[`src/audit_numpy.py`](../src/audit_numpy.py) on 2026-11-30. It independently
recomputed every seed, every nonzero message weight, and all histogram and
witness fields in the 200-modulus census.

| Quantity | Verified result |
| --- | ---: |
| Moduli recomputed | 200 |
| Ordered seeds | 10,271,911 |
| Nonzero-codeword weights evaluated | 154,078,665 |
| Histogram, maximum, or first-witness mismatches | 0 |

The audit does not import project modules and does not use packed binary
codewords. It stores explicit parity arrays and forms each parity coordinate
by ordinary integer sums followed by reduction modulo two. The mathematical
computations use integer arithmetic. The report identifies Python and NumPy
versions, records the precise SHA-256 of the input CSV, and retains every
per-modulus comparison. Wall-clock times are measurements of this run and
will vary across environments.

The Python standard-library checks in `src/verify.py` remain a separate
verification layer. Their report accurately describes their own smaller
independent-enumeration domain. This additional NumPy audit checks the large
odd-modulus histograms as well.

Re-run with NumPy installed:

```sh
python3 src/audit_numpy.py
```

This regenerates the audit report with the current runtime and timestamps;
those incidental fields are not expected to reproduce byte for byte. The
mathematical census fields are expected to agree exactly. This is independent
software verification within an AI-assisted workflow, not external peer review
or a proof-assistant development.

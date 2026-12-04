# GST split helper (sample module)

A small, dependency-free Python module that splits Indian GST on a taxable value:

- **Intra-state** (supplier state = place of supply): half the rate as CGST, half as SGST.
  In a union territory without its own legislature the second half is UTGST.
- **Inter-state or export**: the full rate as IGST.
- **Money is exact**: `Decimal` only (floats are refused), rounded to the paisa with ROUND_HALF_UP.
  CGST and SGST are rounded from the same half amount, so they are always equal.
- **State codes** can be given as `"7"`, `"07"` or a GSTIN (the first two digits are used).

Written fresh for this showcase from the public GST rules. It is not code from Solidev Books.

## Use

```python
from gst_split import split_gst, summarise, Line

s = split_gst("1000", "18", supplier="29", place_of_supply="27")
s.igst        # Decimal('180.00')
s.inter_state # True

totals = summarise(
    [Line("1200", "18"), Line("350", "5")],
    supplier="29",
    place_of_supply="29",
)
totals["cgst"], totals["sgst"], totals["total"]
```

## Test

From the repository root (Python 3.10+):

```bash
python -m pip install pytest
python -m pytest sample -q
```

## Files

| File | What it is |
|---|---|
| `gst_split.py` | The module: `state_code`, `split_gst`, `summarise`, `to_paise` |
| `test_gst_split.py` | pytest tests: intra/inter-state, UTGST, exports, rounding, bad input |
| `conftest.py` | Lets pytest import the module when run from the repository root |

## Not covered

This helper does not handle cess, reverse charge, composition scheme, tax-inclusive prices,
rate lookups by HSN/SAC code or the "Other Territory" code (97, which also carries UTGST).
Check current GST rules before using it for real filings.

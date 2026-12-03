"""Split Indian GST on a taxable value into CGST + SGST/UTGST or IGST.

This is a small, generic helper written for the Solidev Books showcase.
It follows the public GST rules and is not the code that runs in the product.

Rules it applies:

* Same state for supplier and place of supply (intra-state): half the rate
  is CGST and half is SGST (or UTGST in a union territory without its own
  legislature).
* Different states, or supply outside India (intra-state test fails):
  the full rate is IGST.
* Money is handled with ``Decimal`` and rounded to the paisa (0.01) with
  ROUND_HALF_UP. CGST and SGST are rounded separately from the same half
  amount, so they are always equal.

Example:
    >>> s = split_gst("1000", "18", supplier="29", place_of_supply="29")
    >>> (str(s.cgst), str(s.sgst), str(s.igst), str(s.total))
    ('90.00', '90.00', '0.00', '1180.00')
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Iterable, Union

Number = Union[str, int, Decimal]

PAISA = Decimal("0.01")

# GST state codes of union territories that have no legislature of their own.
# Intra-state supplies there carry UTGST instead of SGST.
UTGST_STATE_CODES = frozenset({"04", "26", "31", "35", "38"})

_GSTIN_RE = re.compile(r"^\d{2}[A-Z0-9]{13}$")
_STATE_CODE_RE = re.compile(r"^\d{1,2}$")


class GstInputError(ValueError):
    """Raised when an amount, rate or state code is not usable."""


@dataclass(frozen=True)
class GstSplit:
    """Result of one GST split. All amounts are rounded to the paisa."""

    taxable_value: Decimal
    rate: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    inter_state: bool
    second_component: str  # "SGST" or "UTGST" (label for the ``sgst`` field)

    @property
    def total_tax(self) -> Decimal:
        return self.cgst + self.sgst + self.igst

    @property
    def total(self) -> Decimal:
        return self.taxable_value + self.total_tax


def to_paise(value: Decimal) -> Decimal:
    """Round a Decimal to two places, half up (0.005 -> 0.01)."""
    return value.quantize(PAISA, rounding=ROUND_HALF_UP)


def _to_decimal(value: Number, field: str) -> Decimal:
    if isinstance(value, float):
        # Floats cannot hold most paisa values exactly; refuse them.
        raise GstInputError(f"{field}: pass a str, int or Decimal, not float")
    try:
        result = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise GstInputError(f"{field}: {value!r} is not a number") from exc
    if not result.is_finite():
        raise GstInputError(f"{field}: {value!r} is not a finite number")
    return result


def state_code(value: str) -> str:
    """Return the 2-digit GST state code from a code ("7", "07") or a GSTIN."""
    text = (value or "").strip().upper()
    if _STATE_CODE_RE.match(text):
        code = text.zfill(2)
    elif _GSTIN_RE.match(text):
        code = text[:2]
    else:
        raise GstInputError(f"state: {value!r} is not a state code or GSTIN")
    if code == "00":
        raise GstInputError("state: 00 is not a valid state code")
    return code


def split_gst(
    taxable_value: Number,
    rate: Number,
    *,
    supplier: str,
    place_of_supply: str,
) -> GstSplit:
    """Split GST for one taxable value.

    Args:
        taxable_value: amount before tax, e.g. "1000" or Decimal("999.99").
        rate: GST rate in percent, e.g. "18" or "0.25".
        supplier: supplier state code or GSTIN.
        place_of_supply: place-of-supply state code or the buyer's GSTIN.
            Use "96" (Other Country) for exports.
    """
    value = _to_decimal(taxable_value, "taxable_value")
    pct = _to_decimal(rate, "rate")
    if value < 0:
        raise GstInputError("taxable_value: must not be negative")
    if not Decimal(0) <= pct <= Decimal(100):
        raise GstInputError("rate: must be between 0 and 100")

    value = to_paise(value)
    supplier_code = state_code(supplier)
    pos_code = state_code(place_of_supply)
    second = "UTGST" if supplier_code in UTGST_STATE_CODES else "SGST"
    zero = Decimal("0.00")

    if supplier_code == pos_code:
        half = to_paise(value * pct / Decimal(200))
        return GstSplit(value, pct, half, half, zero, False, second)

    igst = to_paise(value * pct / Decimal(100))
    return GstSplit(value, pct, zero, zero, igst, True, second)


@dataclass(frozen=True)
class Line:
    """One invoice line for :func:`summarise`."""

    taxable_value: Number
    rate: Number


def summarise(
    lines: Iterable[Line], *, supplier: str, place_of_supply: str
) -> dict[str, Decimal]:
    """Split every line and add the results up.

    Tax is rounded per line, then summed, so the totals match what a reader
    gets by adding the printed line amounts.
    """
    totals = {k: Decimal("0.00") for k in ("taxable_value", "cgst", "sgst", "igst")}
    for line in lines:
        s = split_gst(
            line.taxable_value,
            line.rate,
            supplier=supplier,
            place_of_supply=place_of_supply,
        )
        totals["taxable_value"] += s.taxable_value
        totals["cgst"] += s.cgst
        totals["sgst"] += s.sgst
        totals["igst"] += s.igst
    totals["total_tax"] = totals["cgst"] + totals["sgst"] + totals["igst"]
    totals["total"] = totals["taxable_value"] + totals["total_tax"]
    return totals

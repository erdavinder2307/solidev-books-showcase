"""Tests for gst_split. Run from the repo root: python -m pytest sample -q"""

from decimal import Decimal

import pytest

from gst_split import GstInputError, Line, split_gst, state_code, summarise, to_paise

D = Decimal


class TestStateCode:
    @pytest.mark.parametrize("raw, expected", [("29", "29"), ("7", "07"), (" 07 ", "07")])
    def test_plain_codes(self, raw, expected):
        assert state_code(raw) == expected

    def test_reads_first_two_digits_of_gstin(self):
        # Made-up GSTIN in the right shape; not a real business.
        assert state_code("27ABCDE1234F1Z5") == "27"

    def test_lower_case_gstin(self):
        assert state_code("27abcde1234f1z5") == "27"

    @pytest.mark.parametrize("bad", ["", "abc", "123", "00", "27ABCDE1234F1Z", None])
    def test_rejects_bad_input(self, bad):
        with pytest.raises(GstInputError):
            state_code(bad)


class TestIntraState:
    def test_18_percent_splits_evenly(self):
        s = split_gst("1000", "18", supplier="29", place_of_supply="29")
        assert (s.cgst, s.sgst, s.igst) == (D("90.00"), D("90.00"), D("0.00"))
        assert s.total_tax == D("180.00")
        assert s.total == D("1180.00")
        assert s.inter_state is False
        assert s.second_component == "SGST"

    def test_gstins_from_same_state(self):
        s = split_gst("500", "5", supplier="27ABCDE1234F1Z5", place_of_supply="27PQRSX6789K1Z2")
        assert (s.cgst, s.sgst) == (D("12.50"), D("12.50"))

    def test_halves_stay_equal_when_rounding(self):
        # 18% of 0.15 = 0.027 -> half 0.0135 -> 0.01 each (not 0.02 + 0.01).
        s = split_gst("0.15", "18", supplier="29", place_of_supply="29")
        assert s.cgst == s.sgst == D("0.01")

    def test_union_territory_without_legislature_uses_utgst(self):
        s = split_gst("100", "12", supplier="04", place_of_supply="04")
        assert s.second_component == "UTGST"
        assert (s.cgst, s.sgst) == (D("6.00"), D("6.00"))

    def test_delhi_uses_sgst(self):
        s = split_gst("100", "12", supplier="07", place_of_supply="07")
        assert s.second_component == "SGST"


class TestInterState:
    def test_full_rate_is_igst(self):
        s = split_gst("1000", "18", supplier="29", place_of_supply="27")
        assert (s.cgst, s.sgst, s.igst) == (D("0.00"), D("0.00"), D("180.00"))
        assert s.inter_state is True

    def test_export_is_igst(self):
        s = split_gst("2500", "18", supplier="29", place_of_supply="96")
        assert s.igst == D("450.00")

    def test_zero_rate_is_still_marked_inter_state(self):
        s = split_gst("1000", "0", supplier="29", place_of_supply="27")
        assert s.total_tax == D("0.00")
        assert s.inter_state is True


class TestRounding:
    @pytest.mark.parametrize(
        "raw, expected",
        [(D("1.005"), D("1.01")), (D("1.004"), D("1.00")), (D("2.675"), D("2.68"))],
    )
    def test_half_up_to_paise(self, raw, expected):
        assert to_paise(raw) == expected

    def test_taxable_value_is_rounded_first(self):
        s = split_gst("99.999", "18", supplier="29", place_of_supply="27")
        assert s.taxable_value == D("100.00")
        assert s.igst == D("18.00")

    def test_fractional_rate(self):
        s = split_gst("10000", "0.25", supplier="29", place_of_supply="27")
        assert s.igst == D("25.00")


class TestValidation:
    def test_rejects_float(self):
        with pytest.raises(GstInputError, match="float"):
            split_gst(0.1, "18", supplier="29", place_of_supply="29")

    @pytest.mark.parametrize("rate", ["-1", "100.01", "abc", "NaN"])
    def test_rejects_bad_rate(self, rate):
        with pytest.raises(GstInputError):
            split_gst("100", rate, supplier="29", place_of_supply="29")

    def test_rejects_negative_value(self):
        with pytest.raises(GstInputError):
            split_gst("-1", "18", supplier="29", place_of_supply="29")


class TestSummarise:
    def test_rounds_per_line_then_sums(self):
        lines = [Line("0.15", "18"), Line("0.15", "18"), Line("1000", "5")]
        t = summarise(lines, supplier="29", place_of_supply="29")
        assert t["cgst"] == D("25.02")  # 0.01 + 0.01 + 25.00
        assert t["sgst"] == D("25.02")
        assert t["igst"] == D("0.00")
        assert t["taxable_value"] == D("1000.30")
        assert t["total"] == D("1050.34")

    def test_empty_invoice(self):
        t = summarise([], supplier="29", place_of_supply="27")
        assert t["total"] == D("0.00")

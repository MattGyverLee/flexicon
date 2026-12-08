#
#   test_600_wordform_str_arg.py
#
#   Offline test for issue 600: WordformOperations methods given a str
#   (or other wrong type) must raise FP_ParameterError, not a raw
#   AttributeError.
#
#   Copyright 2026
#

import pytest
from unittest.mock import MagicMock

from flexicon.code.FLExProject import FP_ParameterError
from flexicon.code.TextsWords.WordformOperations import WordformOperations


def _ops():
    ops = object.__new__(WordformOperations)
    ops.project = MagicMock()
    return ops


class TestResolveWordformRejectsWrongTypes:
    @pytest.mark.parametrize("bad", ["running", "", None, 1.5, ["x"], b"x"])
    def test_resolver_wrong_type_raises_fp_parameter_error(self, bad):
        with pytest.raises(FP_ParameterError) as exc:
            _ops()._Resolve(bad, "WfiWordform")
        assert "WfiWordform" in str(exc.value)

    @pytest.mark.parametrize("form", ["running", ""])
    def test_str_that_is_not_a_guid_points_at_find(self, form):
        # A str is read as a GUID (typed object resolution); a word form
        # is not one, and the message says how to look it up instead.
        with pytest.raises(FP_ParameterError) as exc:
            _ops()._Resolve(form, "WfiWordform")
        assert "not a GUID" in str(exc.value)
        assert "Find" in str(exc.value)

    def test_get_form_str_raises_fp_parameter_error(self):
        with pytest.raises(FP_ParameterError):
            _ops().GetForm("running")

    def test_resolver_rejects_object_of_another_class(self):
        # Before typed object resolution any object with a Form passed.
        wf = MagicMock()
        wf.ClassName = "Other"
        with pytest.raises(FP_ParameterError):
            _ops()._Resolve(wf, "WfiWordform")

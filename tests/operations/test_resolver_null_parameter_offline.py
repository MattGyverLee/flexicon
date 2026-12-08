#
#   test_resolver_null_parameter_offline.py
#
#   Methods whose private resolver used to run _ValidateParam keep raising
#   FP_NullParameterError for None after moving onto _Resolve (which on its
#   own raises FP_ParameterError for None). One method per class.
#
#   Copyright 2026
#

import importlib
from unittest.mock import MagicMock

import pytest

from flexicon.code.exceptions import FP_NullParameterError

CASES = [
    ("Notebook.AnthropologyOperations", "AnthropologyOperations", "GetName"),
    ("Notebook.DataNotebookOperations", "DataNotebookOperations", "GetTitle"),
    ("System.CheckOperations", "CheckOperations", "GetName"),
    ("TextsWords.DiscourseOperations", "DiscourseOperations", "GetChartName"),
    ("TextsWords.ParagraphOperations", "ParagraphOperations", "GetText"),
    ("TextsWords.TextOperations", "TextOperations", "GetName"),
]


@pytest.mark.parametrize("module_name,class_name,method", CASES)
def test_none_raises_null_parameter_error(module_name, class_name, method):
    mod = importlib.import_module("flexicon.code." + module_name)
    ops = getattr(mod, class_name)(MagicMock(writeEnabled=True))
    with pytest.raises(FP_NullParameterError):
        getattr(ops, method)(None)

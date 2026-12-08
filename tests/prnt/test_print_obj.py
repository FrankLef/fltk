from pathlib import Path
from unittest.mock import Mock

import pytest

import fltk.prnt.print_obj as print_obj


@pytest.mark.parametrize(
    ("ptype", "method", "extension"),
    [
        ("html", "write_html", ".html"),
        ("pdf", "write_image", ".pdf"),
        ("svg", "write_image", ".svg"),
    ],
)
def test_figure_export_strategies(monkeypatch, tmp_path, ptype, method, extension):
    class Figure:
        pass

    figure = Figure()
    export = Mock()
    setattr(figure, method, export)
    monkeypatch.setattr(print_obj.go, "Figure", Figure)
    printer = print_obj.PrintObj(tmp_path, width=800, height=600)

    printer.run({"chart": figure}, ptype)

    if ptype == "html":
        export.assert_called_once_with(tmp_path / f"chart{extension}")
    else:
        export.assert_called_once_with(
            tmp_path / f"chart{extension}", width=800, height=600
        )


def test_show_strategy_calls_show(tmp_path):
    obj = Mock()

    print_obj.PrintObj(tmp_path).run({"item": obj}, "show")

    obj.show.assert_called_once_with()


def test_none_strategy_does_not_call_object(tmp_path):
    obj = Mock()

    print_obj.PrintObj(tmp_path).run({"item": obj}, "none")

    obj.show.assert_not_called()


def test_export_strategy_rejects_unsupported_object(tmp_path):
    with pytest.raises(TypeError, match="Cannot handle object"):
        print_obj.PrintObj(tmp_path).run({"item": object()}, "html")


def test_empty_objects_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="dictionary of objects is empty"):
        print_obj.PrintObj(Path(tmp_path)).run({}, "none")

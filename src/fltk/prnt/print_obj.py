import warnings

from pathlib import Path  # noqa
from typing import Any, Protocol
from enum import StrEnum, auto
from great_tables import GT
import plotly.graph_objects as go
from rich.console import Console

from fltk.prnt.print_msg import PrintMsg, custom_theme


# This is a known bug in plotly 6.3.1, maybe will not be necessary in a future version
warnings.filterwarnings("ignore", category=DeprecationWarning, message=".*engine.*")

console = Console(theme=custom_theme)


class PrintStrategy(Protocol):
    def execute(
        self,
        obj: Any,
        name: str,
        path: Path,
        width: float,
        height: float,
    ) -> None: ...


class NoOpStrategy:
    def execute(
        self,
        obj: Any,
        name: str,
        path: Path,
        width: float,
        height: float,
    ) -> None:
        pass


class ShowStrategy:
    def execute(
        self,
        obj: Any,
        name: str,
        path: Path,
        width: float,
        height: float,
    ) -> None:
        obj.show()


class HtmlStrategy:
    def execute(
        self,
        obj: Any,
        name: str,
        path: Path,
        width: float,
        height: float,
    ) -> None:
        fn = name + ".html"
        path_fn = path.joinpath(fn)
        if isinstance(obj, go.Figure):
            obj.write_html(path_fn)
        elif isinstance(obj, GT):
            obj.write_raw_html(path_fn)
        else:
            raise TypeError(f"Cannot handle object of type '{type(obj)}'")
        PrintMsg(fn, type="trace").print()


class PdfStrategy:
    def execute(
        self,
        obj: Any,
        name: str,
        path: Path,
        width: float,
        height: float,
    ) -> None:
        fn = name + ".pdf"
        path_fn = path.joinpath(fn)
        if isinstance(obj, go.Figure):
            obj.write_image(path_fn, width=width, height=height)
        elif isinstance(obj, GT):
            obj.gtsave(path_fn)
        else:
            raise TypeError(f"Cannot handle object of type '{type(obj)}'")
        PrintMsg(fn, type="trace").print()


class SvgStrategy:
    def execute(
        self,
        obj: Any,
        name: str,
        path: Path,
        width: float,
        height: float,
    ) -> None:
        fn = name + ".svg"
        path_fn = path.joinpath(fn)
        if isinstance(obj, go.Figure):
            obj.write_image(path_fn, width=width, height=height)
        elif isinstance(obj, GT):
            obj.gtsave(path_fn)
        else:
            raise TypeError(f"Cannot handle object of type '{type(obj)}'")
        PrintMsg(fn, type="trace").print()


class PrintObj:
    class PrintType(StrEnum):
        NONE = auto()
        SHOW = auto()
        HTML = auto()
        PDF = auto()
        SVG = auto()

    def __init__(
        self, path: Path, width: float = 450 * 16 / 9, height: float = 450
    ) -> None:
        self.path = path
        self.width = width
        self.height = height
        self._strategies: dict[PrintObj.PrintType, PrintStrategy] = {
            self.PrintType.NONE: NoOpStrategy(),
            self.PrintType.SHOW: ShowStrategy(),
            self.PrintType.HTML: HtmlStrategy(),
            self.PrintType.PDF: PdfStrategy(),
            self.PrintType.SVG: SvgStrategy(),
        }

    def run(self, objs: dict[str, Any], ptype: PrintType | str) -> None:
        if not objs:
            raise ValueError("The dictionnary of objects is empty.")

        ptype = ptype.lower()  # type: ignore[arg-type]
        if ptype not in self.PrintType:
            raise TypeError(f"'{ptype}' is an invalid PType value.")

        if ptype in (self.PrintType.HTML, self.PrintType.PDF, self.PrintType.SVG):
            self.start_msg()

        for name, obj in objs.items():
            self.execute(obj, name=name, ptype=ptype)

    def start_msg(self) -> None:
        console.print("[process]Exporting file to:[/process]")
        console.print(f"[info]{self.path}[/info]")

    def execute(self, obj: Any, name: str, ptype: PrintType | str):
        strategy = self._strategies.get(ptype)  # type: ignore[arg-type]
        if strategy is None:
            raise KeyError(f"'{ptype}' is an invalid ptype.")
        strategy.execute(
            obj=obj,
            name=name,
            path=self.path,
            width=self.width,
            height=self.height,
        )

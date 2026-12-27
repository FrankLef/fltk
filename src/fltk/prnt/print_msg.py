from enum import StrEnum, auto
from rich.console import Console
from rich.theme import Theme


custom_theme = Theme(
    {
        "modul": "gold3",
        "process": "dark_orange",
        "trace": "grey69",
        "debug": "dim cyan",
        "info": "cyan",
        "success": "green",
        "warn": "yellow",
        "fail": "magenta reverse",
    }
)

console = Console(theme=custom_theme)


class PrintMsg:
    class MsgType(StrEnum):
        PROCESS = auto()
        TRACE = auto()
        DEBUG = auto()
        INFO = auto()
        SUCCESS = auto()
        WARN = auto()
        FAIL = auto()

    def __init__(self, text: str, type: MsgType | str) -> None:
        self.text = text
        self.type = type.lower()

    def write_msg(self) -> str:
        """Format a string to output to console using `rich`.

        For more standardized and formal messages use `loguru`.

        Returns:
            str: Formatted string used by `rich`.
        """

        match self.type:
            case self.MsgType.PROCESS:
                fmt = ("[process]", "", "[/process]")
            case self.MsgType.TRACE:
                fmt = ("[trace]", " ", "[/trace]")
            case self.MsgType.DEBUG:
                fmt = ("[debug]", " ", "[/debug]")
            case self.MsgType.INFO:
                fmt = ("[info]", "\u2139 ", "[/info]")
            case self.MsgType.SUCCESS:
                # no space after symbol
                fmt = ("[success]", "\u2713", "[/success]")
            case self.MsgType.WARN:
                fmt = ("[warn]", "\u26a0 ", "[/warn]")
            case self.MsgType.FAIL:
                fmt = ("[fail]", "\u2716 ", "[/fail]")
            case _:
                raise KeyError(f"'{type}' is an invalid rich msg type.")

        msg = fmt[0] + " ".join([fmt[1], self.text]) + fmt[2]
        return msg

    def print(self) -> str:
        """Sent message to console using `rich`.

        Returns:
            str: Formatted string to use by `rich`.
        """
        msg = self.write_msg()
        console.print(msg)
        return msg

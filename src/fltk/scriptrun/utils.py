import warnings
from pathlib import Path
from typing import Literal

import sounddevice as sd
import soundfile as sf
from rich import print as rprint

dir_path = Path(__file__).resolve().parent


def print_run(dir: str, pat: str | None, emo: str) -> None:
    """Print the run message."""
    text: str = f"\n:{emo}: Running the modules in [orchid]{dir}[/orchid]"
    if pat:
        text = text + f" with pattern [orchid]{pat}[/orchid]"
    msg = f"[cyan]{text}[/cyan]"
    rprint(msg)


def print_process(modul_nm: str, modul_doc: str | None) -> None:
    """Print the process message."""
    text = f"[cyan]Processing [orchid]{modul_nm}[/orchid][/cyan]"
    # msg = f"[cyan]\u21BB  {text}[/cyan]"
    msg = f":arrows_counterclockwise: {text}"
    rprint(msg)
    if modul_doc is not None:
        doc_msg = f"\u2139  {modul_doc}"
        rprint(doc_msg)


def print_skip(modul_nm: str) -> None:
    """Print the skip message."""
    msg = f"\u26a0[yellow]  Skip [orchid]{modul_nm}[/orchid][/yellow]"
    rprint(msg)


def print_complete(modul_nm: str) -> None:
    """Print the complete message."""
    text = f"Completed [orchid]{modul_nm}[/orchid]\n"
    msg = f"[green]\u2705 {text}[/green]"
    rprint(msg)


def print_timer(exec_time: float) -> None:
    """Print the execution time."""
    msg = f"[yellow]Execution time: [bold dark_orange]{exec_time:.3f}[/bold dark_orange] seconds.[/yellow]"
    rprint(msg)


def play_ring(choice: Literal["success", "error"]) -> None:
    files = {
        "success": "kids-cartoon-close-bells-2256.wav",
        "error": "mixkit-game-show-wrong-answer-buzz-950.wav",
    }
    try:
        file_name = files[choice]
        file = str(dir_path.joinpath(file_name))
    except KeyError as e:
        e.add_note(f"'{choice}' is an invalid sound name.")
        raise
    play_sound(file)


def play_sound(file: str) -> None:
    """Play sound from file. Platform independent."""
    # NOTE: Must register the filter inside the function before sd.play() to ensure typer does not reset wranings.
    # NOTE: Important to have (?s) to make suremultiline not a problem for warnings.
    warnings.filterwarnings(
        "ignore",
        message=r"(?s).*Setting the shape on a NumPy array has been deprecated.*",
        category=DeprecationWarning,
    )
    data, fs = sf.read(file, dtype="float32")
    sd.play(data, fs)
    sd.wait()

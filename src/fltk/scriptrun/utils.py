from pathlib import Path
from rich import print as rprint
# import winsound
import sounddevice as sd
import soundfile as sf
import warnings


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


def ring_success() -> None:
    play_sound("kids-cartoon-close-bells-2256.wav")


def ring_error() -> None:
    play_sound("mixkit-game-show-wrong-answer-buzz-950.wav")

def play_sound(file: str) -> None:
    # NOTE: Must register the filter inside the function before sd.play() to ensure typer does not reset wranings.
    # NOTE: Important to have (?s) to make suremultiline not a problem for warnings.
    warnings.filterwarnings(
        "ignore",
        message=r"(?s).*Setting the shape on a NumPy array has been deprecated.*",
        category=DeprecationWarning,
        )
    sound_file = str(dir_path.joinpath(file))
    # data, fs = sf.read(sound_file, dtype='float32')
    data, fs = sf.read(sound_file, dtype='float32', always_2d=True)
    sd.play(data, fs)
    sd.wait()


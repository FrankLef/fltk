from datetime import datetime
from pathlib import Path
from typing import Any, Literal

import polars as pl
from joblib import Memory

from .base import SpecsVar
from .specs_mastr import SpecsMastr


def fetch_specs(path: Path, file_ext: str, prefix: str) -> dict[str, Any]:
    """_summary_

    Args:
        path (Path): Path to directory containing the specs files.
        file_ext (str): Specs file extension.
        prefix (str): Specs file's prefix.

    Raises:
        FileNotFoundError: No specs file found.

    Returns:
        dict[str, Any]: Dictionnary of specs files' information.
    """
    pat: str = f"{prefix}*.{file_ext}"
    files = [file for file in path.glob(pat) if file.is_file()]
    if files:
        specs_files = {}
        for file in files:
            mtime = file.stat().st_mtime  # only used to validate the cache.
            specs_nm = file.stem.replace(prefix, "")
            specs_files[specs_nm] = [file, mtime]
    else:
        msg: str = f"No specs file found.\npattern: '{pat}'\npath: {path}"
        raise FileNotFoundError(msg)
    return specs_files


def load_specs(
    name: str,
    path: Path,
    file_ext: Literal["xlsx", "ods"],
    *,
    prefix: str = "specs_",
    cache_nm: str = ".specs_cache",
    clear_cache: bool = False,
) -> SpecsMastr:
    """Create a specs master using specs files.

    Args:
        name (str): Specs master name.
        path (Path): Path to directory containing the specs files.
        file_ext (Literal[&quot;xlsx&quot;, &quot;ods&quot;]): Specs file extension.
        prefix (str, optional): Specs file's prefix. Defaults to "specs_".
        cache_nm (str, optional): Cache name. Defaults to ".specs_cache".
        clear_cache (bool, optional): True, reset the cache. Defaults to False.

    Raises:
        TypeError: The file extension is invalid.

    Returns:
        SpecsMastr: Instance of Specs Master class.
    """

    if file_ext == "xlsx":
        read_file = pl.read_excel
    elif file_ext == "ods":
        read_file = pl.read_ods  # type: ignore[assignment]
    else:
        raise TypeError(f"'{file_ext}' is and invalid file ext for specs.")

    # NOTE: must fetch_specs first to avoid creating cache when no file found. e.g. when doing tests.
    specs_files = fetch_specs(path=path, file_ext=file_ext, prefix=prefix)

    cache_path: Path = path.joinpath(cache_nm)
    memory = Memory(cache_path, verbose=0)

    @memory.cache
    def initialize_specs(name: str, specs_files: dict[str, Any]) -> SpecsMastr:
        print(f"Specs cache '{name}' updated {datetime.now().isoformat()}.")
        specs_mastr = SpecsMastr(name)
        for specs_nm, val in specs_files.items():
            data = read_file(
                val[0],
                sheet_id=1,
                schema_overrides={
                    SpecsVar.GROUP: pl.String,
                    SpecsVar.LINE: pl.String,
                    SpecsVar.SKIPPED: pl.Boolean,
                    SpecsVar.ROLE: pl.String,
                    SpecsVar.RULE: pl.String,
                },
            )
            specs_mastr.append(specs_nm, data=data)
        return specs_mastr

    # NOTE: clear the cache to force its update
    if clear_cache:
        initialize_specs.clear()

    specs_mastr = initialize_specs(name=name, specs_files=specs_files)
    return specs_mastr

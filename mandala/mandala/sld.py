"""SLD <-> SLX, done by the smx-converter (its ``smxconv`` package).

``smxconv`` is used when it is installed. Otherwise it is taken from the
folder named by the environment variable ``SMX_CONVERTER_DIR`` or, failing
that, from a folder ``smx-converter`` found next to one of this project's
parent folders.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Callable, Optional

from .slx import PathLike

ENV_VAR = "SMX_CONVERTER_DIR"


class SldError(RuntimeError):
    """A conversion the smx-converter could not do (bad file, existing output, ...)."""


class ConverterNotFound(SldError):
    pass


def _candidates():
    if os.environ.get(ENV_VAR):
        yield Path(os.environ[ENV_VAR])
    for parent in Path(__file__).resolve().parents:
        yield parent / "smx-converter"


def _smxconv():
    try:
        import smxconv
        return smxconv
    except ImportError:
        pass
    for folder in _candidates():
        if (folder / "smxconv" / "__init__.py").is_file():
            sys.path.insert(0, str(folder))
            import smxconv
            return smxconv
    raise ConverterNotFound(
        "SLD files need the smx-converter. Install it (pip install -e <its folder>) "
        f"or set {ENV_VAR} to its folder.")


def _convert(function: str, source: PathLike, out_dir: PathLike, overwrite: bool,
             **options) -> Path:
    smxconv = _smxconv()
    options = {name: value for name, value in options.items() if value is not None}
    try:
        return Path(getattr(smxconv, function)(source, out_dir, overwrite=overwrite, **options))
    except smxconv.ConvertError as problem:
        raise SldError(str(problem)) from problem
    except TypeError as problem:
        if "unexpected keyword argument" not in str(problem):
            raise
        # an smx-converter from before PNG pictures, exact write-back or several processes
        raise SldError(f"the smx-converter that was found is too old for this ({problem}); "
                       f"update it") from problem


def _several(workers: int) -> Optional[int]:
    """``workers`` as the converter is to be told: nothing at all for 1, its own way of working."""
    return None if workers == 1 else workers


def sld_to_slx(source: PathLike, out_dir: PathLike, overwrite: bool = False,
               png: bool = True, workers: int = 1) -> Path:
    """SLD -> SLX project ``out_dir/<name>/<name>.slx``. Returns the ``.slx`` path.

    The pictures are PNG files, or BMP with ``png=False``. The converter also
    puts a copy of the SLD into the project (``<name>.sld.original``).
    ``workers`` is the number of processes it may share the frames out between.
    """
    return _convert("sld_to_slx", source, out_dir, overwrite, png=True if png else None,
                    workers=_several(workers))


def slx_to_sld(source: PathLike, out_dir: PathLike, overwrite: bool = False,
               original: Optional[PathLike] = None,
               log: Optional[Callable[[str], None]] = None, workers: int = 1) -> Path:
    """SLX project -> ``out_dir/<name>.sld``. Returns the SLD path.

    With the SLD the project was made from, everything that was not changed
    comes back exactly. The converter finds the copy in the project folder on
    its own; ``original`` names another file. ``log`` gets the converter's
    messages, which say how much was taken over unchanged. ``workers`` is the
    number of processes it may share the frames out between.
    """
    return _convert("slx_to_sld", source, out_dir, overwrite,
                    original=None if original is None else os.fspath(original), log=log,
                    workers=_several(workers))

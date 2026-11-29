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


def _convert(function: str, source: PathLike, out_dir: PathLike, overwrite: bool) -> Path:
    smxconv = _smxconv()
    try:
        return Path(getattr(smxconv, function)(source, out_dir, overwrite=overwrite))
    except smxconv.ConvertError as problem:
        raise SldError(str(problem)) from problem


def sld_to_slx(source: PathLike, out_dir: PathLike, overwrite: bool = False) -> Path:
    """SLD -> SLX project ``out_dir/<name>/<name>.slx``. Returns the ``.slx`` path."""
    return _convert("sld_to_slx", source, out_dir, overwrite)


def slx_to_sld(source: PathLike, out_dir: PathLike, overwrite: bool = False) -> Path:
    """SLX project -> ``out_dir/<name>.sld``. Returns the SLD path."""
    return _convert("slx_to_sld", source, out_dir, overwrite)

"""Pre- and post-processing Python library for TOUGH."""

from . import (
    _cli as _cli,
    _typing as typing,
    meshmaker as meshmaker,
    properties as properties,
)
from .__about__ import __version__ as __version__
from ._io import *
from ._run import run as run
from .core import *
from .legacy import *
from .utils import *


__all__ = [x for x in dir() if not x.startswith("_")]  # type: ignore
__all__ += [
    "__version__",
]

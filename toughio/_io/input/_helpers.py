from __future__ import annotations

import os
import pathlib
from collections.abc import Callable, Sequence
from io import TextIOWrapper
from typing import Any, Literal, TextIO

from ..._common import filetype_from_filename, register_format


def read(
    filename: str | os.PathLike | TextIO,
    file_format: (
        Literal[
            "tough",
            "tough2",
            "tough3",
            "tough4",
            "toughreact",
            "toughreact-flow",
            "toughreact-solute",
            "toughreact-chemical",
            "itough2",
            "json",
        ]
        | None
    ) = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """
    Read TOUGH input file.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Input file name or buffer.
    file_format : {'tough', 'tough2', 'tough3', 'tough4', 'toughreact', 'toughreact-flow', 'toughreact-solute', 'toughreact-chemical', 'itough2', 'json'}, optional
        Input file format. If omitted, infer it from the filename or use
        ``"tough"`` for an open text file. Other text buffers require an
        explicit format.

    Other Parameters
    ----------------
    **kwargs
        Additional keyword arguments passed to the selected reader.

    Returns
    -------
    dict
        TOUGH input parameters.

    """
    resolved_format, simulator = _get_file_format_simulator(filename, file_format)

    return _reader_map[resolved_format](filename, simulator=simulator, **kwargs)


def write(
    filename: str | os.PathLike | TextIO,
    parameters: dict[str, Any],
    file_format: (
        Literal[
            "tough",
            "tough2",
            "tough3",
            "tough4",
            "toughreact",
            "toughreact-flow",
            "toughreact-solute",
            "toughreact-chemical",
            "itough2",
            "json",
        ]
        | None
    ) = None,
    **kwargs: Any,
) -> None:
    """
    Write TOUGH input file.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Output file name or buffer.
    parameters : dict
        Parameters to export.
    file_format : {'tough', 'tough2', 'tough3', 'tough4', 'toughreact', 'toughreact-flow', 'toughreact-solute', 'toughreact-chemical', 'itough2', 'json'}, optional
        Output file format. If omitted, infer it from the filename or use
        ``"tough"`` for an open text file. Other text buffers require an
        explicit format.

    Other Parameters
    ----------------
    **kwargs
        Additional keyword arguments passed to the selected writer.

    """
    resolved_format, simulator = _get_file_format_simulator(filename, file_format)
    _writer_map[resolved_format](filename, parameters, simulator=simulator, **kwargs)


def _get_file_format_simulator(
    filename: str | os.PathLike | TextIO,
    file_format: str | None,
    default: str = "tough",
) -> tuple[str, str]:
    """
    Resolve the input format and simulator.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        File path or text buffer.
    file_format : str or None
        Explicitly requested format, or None to infer it.
    default : str, optional
        Format used when no filename or extension matches.

    Returns
    -------
    tuple of str
        Resolved format and simulator.

    """
    if not file_format:
        if not isinstance(filename, TextIOWrapper):
            if not isinstance(filename, (str, os.PathLike)):
                raise TypeError("file_format must be specified for this text buffer")
                
            filename = pathlib.Path(filename).name
            file_format = _filename_to_file_format.get(filename)

        if not file_format:
            file_format = filetype_from_filename(
                filename, _extension_to_filetype, default
            )

    if not file_format:
        file_format = "tough"

    return file_format, _file_format_to_simulator.get(file_format, "tough")


def register(
    file_format: str,
    extensions: Sequence[str],
    reader: Callable[..., Any],
    writer: Callable[..., Any] | None = None,
) -> None:
    """
    Register a new input format.

    Parameters
    ----------
    file_format : str
        File format name.
    extensions : Sequence[str]
        Extensions to associate with the format.
    reader : Callable
        Reader to register.
    writer : Callable, optional
        Writer to register.

    """
    register_format(
        fmt=file_format,
        ext_to_fmt=_extension_to_filetype,
        reader_map=_reader_map,
        writer_map=_writer_map,
        extensions=extensions,
        reader=reader,
        writer=writer,
    )


_extension_to_filetype: dict[str, str] = {}
_reader_map: dict[str, Callable[..., Any]] = {}
_writer_map: dict[str, Callable[..., Any]] = {}

_filename_to_file_format = {
    "INFILE": "tough",
    "MESH": "tough",
    "INCON": "tough",
    "GENER": "tough",
    "flow.inp": "toughreact-flow",
    "solute.inp": "toughreact-solute",
    "chemical.inp": "toughreact-chemical",
}

_file_format_to_simulator = {
    "tough": "tough",
    "toughreact": "toughreact",
    "toughreact-flow": "toughreact",
    "toughreact-solute": "toughreact",
    "toughreact-chemical": "toughreact",
    "tough2": "tough",
    "tough3": "tough3",
    "tough4": "tough4",
    "itough2": "tough",
}

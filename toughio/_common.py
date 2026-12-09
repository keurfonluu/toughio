from __future__ import annotations

import os
from contextlib import contextmanager
from io import TextIOWrapper
from typing import TYPE_CHECKING, overload

import numpy as np


if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Mapping, MutableMapping, Sequence
    from typing import IO, Any, BinaryIO, Literal, TextIO, TypeGuard

    from numpy.typing import NDArray


def str2format(fmt: str) -> list[str]:
    """
    Convert comma-separated format tokens to Python format strings.

    Parameters
    ----------
    fmt : str
        Comma-separated field widths and type codes.

    Returns
    -------
    list of str
        Python format strings for the fields.

    """
    token_to_format = {
        "s": "",
        "S": "",
        "d": "g",
        "f": "f",
    }

    base_fmt = "{{:{}}}"
    out = [
        (
            base_fmt.format(f"{token[:-1]}.{token[:-1]}")
            if token[-1].lower() == "s"
            else base_fmt.format(f">{token[:-1]}{token_to_format[token[-1]]}")
        )
        for token in fmt.split(",")
    ]

    return out


def get_label_length(label: str) -> int:
    """
    Get the length of a cell label.

    Parameters
    ----------
    label : str
        String beginning with a cell label.

    Returns
    -------
    int
        Label length, from 5 to 9 characters.

    """
    label_length = 5
    while label_length < len(label) and label[label_length].isdigit():
        label_length += 1

    return max(min(label_length, 9), 5)


def register_format(
    fmt: str,
    ext_to_fmt: MutableMapping[str, str],
    reader_map: MutableMapping[str, Callable[..., Any]],
    writer_map: MutableMapping[str, Callable[..., Any]],
    extensions: Sequence[str],
    reader: Callable[..., Any] | None = None,
    writer: Callable[..., Any] | None = None,
) -> None:
    """
    Register a format and its reader and writer.

    Parameters
    ----------
    fmt : str
        Format name.
    ext_to_fmt : mutable mapping of str to str
        Mapping of file extensions to format names, updated in place.
    reader_map, writer_map : mutable mapping of str to callable
        Registries updated with the supplied reader and writer.
    extensions : sequence of str
        File extensions to associate with the format.
    reader, writer : callable, optional
        Reader and writer to register, respectively.

    """
    for ext in extensions:
        ext_to_fmt[ext] = fmt

    if reader is not None:
        reader_map[fmt] = reader

    if writer is not None:
        writer_map[fmt] = writer


def filetype_from_filename(
    filename: str | os.PathLike[str] | TextIOWrapper,
    ext_to_fmt: Mapping[str, str],
    default: str = "",
) -> str:
    """
    Determine the file type from a filename extension.

    Parameters
    ----------
    filename : str | PathLike | TextIOWrapper
        File path or open text file.
    ext_to_fmt : mapping of str to str
        Mapping of lowercase extensions to format names.
    default : str, optional
        Format returned for an unknown extension or an open text file.

    Returns
    -------
    str
        Matched format or the default.

    """
    if not isinstance(filename, TextIOWrapper):
        ext = os.path.splitext(filename)[1].lower()

        return ext_to_fmt[ext] if ext in ext_to_fmt else default

    else:
        return default


@overload
@contextmanager
def open_file(
    path_or_buffer: str | os.PathLike | TextIO, mode: Literal["r", "w"]
) -> Generator[TextIO, None, None]: ...


@overload
@contextmanager
def open_file(
    path_or_buffer: str | os.PathLike | BinaryIO, mode: Literal["rb", "wb"]
) -> Generator[BinaryIO, None, None]: ...


@overload
@contextmanager
def open_file(
    path_or_buffer: str | os.PathLike | TextIO | BinaryIO, mode: str
) -> Generator[TextIO | BinaryIO, None, None]: ...


@contextmanager
def open_file(
    path_or_buffer: str | os.PathLike | TextIO | BinaryIO, mode: str
) -> Generator[IO[Any], None, None]:
    """
    Open a path or use an existing file buffer.

    Parameters
    ----------
    path_or_buffer : str | PathLike | file object
        File path or buffer compatible with the requested mode.
    mode : str
        File opening mode.

    Yields
    ------
    file object
        Opened file or the supplied buffer. Files opened here are closed on
        exit; supplied buffers remain open.

    """

    def is_buffer(
        obj: str | os.PathLike | TextIO | BinaryIO, mode: str
    ) -> TypeGuard[TextIO | BinaryIO]:
        return ("r" in mode and hasattr(obj, "read")) or (
            "w" in mode and hasattr(obj, "write")
        )

    if is_buffer(path_or_buffer, mode):
        yield path_or_buffer

    elif isinstance(path_or_buffer, (str, os.PathLike)):
        with open(path_or_buffer, mode) as f:
            yield f

    else:
        raise TypeError("expected a file path or a compatible file buffer")


def prune_values(
    data: dict[Any, Any] | Sequence[Any] | NDArray[Any], value: object = None
) -> dict[Any, Any] | Sequence[Any]:
    """
    Remove matching dictionary values or trailing sequence values.

    Parameters
    ----------
    data : dict | Sequence | NDArray
        Data to prune. Lists, tuples and arrays are returned as lists; other
        sequences are returned unchanged.
    value : object, optional
        Value to remove.

    Returns
    -------
    dict | Sequence
        Dictionary without matching values, or sequence without trailing
        matching values.

    """
    if isinstance(data, dict):
        return {k: v for k, v in data.items() if v != value}

    elif isinstance(data, (list, tuple, np.ndarray)):
        return [x for i, x in enumerate(data) if any(xx != value for xx in data[i:])]

    else:
        return data

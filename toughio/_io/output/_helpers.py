from __future__ import annotations

import os
from typing import TYPE_CHECKING, overload

import numpy as np

from ..._common import filetype_from_filename, open_file, register_format
from ...core import GeneratorOutput, Output


if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Literal, Optional, TextIO

    from numpy.typing import ArrayLike

    from ...core import ConnectionOutput, ElementOutput, GeneratorOutput

    TimeSeriesFormat = Literal["csv", "petrasim", "tecplot", "tough"]
    ElementFormat = Literal["petrasim", "tecplot", "tough"]
    OutputFormat = Literal["csv", "petrasim", "save", "tecplot", "tough"]


_extension_to_filetype = {}
_reader_map = {}
_writer_map = {}


def register(file_format, extensions, reader, writer=None):
    """
    Register a new output format.

    Parameters
    ----------
    file_format : str
        File format to register.
    extensions : array_like
        List of extensions to associate to the new format.
    reader : callable
        Read function.
    writer : callable or None, optional, default None
        Write function.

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


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Literal["save"],
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
    connection: bool = False,
) -> list[ElementOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Literal["save"],
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
    connection: bool = False,
) -> ElementOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Literal["save"],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
    connection: bool = False,
) -> ElementOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: ElementFormat,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
    connection: Literal[False] = False,
) -> list[ElementOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: TimeSeriesFormat,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
    *,
    connection: Literal[True],
) -> list[ConnectionOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: TimeSeriesFormat,
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: Optional[Sequence[int]],
    connection: Literal[True],
) -> list[ConnectionOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: ElementFormat,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
    connection: Literal[False] = False,
) -> ElementOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: ElementFormat,
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
    connection: Literal[False] = False,
) -> ElementOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: TimeSeriesFormat,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
    connection: Literal[True],
) -> ConnectionOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: ElementFormat,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
    connection: bool = False,
) -> list[ElementOutput] | list[ConnectionOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Literal["csv"],
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
    connection: Literal[False] = False,
) -> list[ElementOutput] | list[GeneratorOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Literal["csv"],
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
    connection: Literal[False] = False,
) -> ElementOutput | GeneratorOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Literal["csv"],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
    connection: Literal[False] = False,
) -> ElementOutput | GeneratorOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: TimeSeriesFormat,
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
    connection: Literal[True],
) -> ConnectionOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
    connection: bool = False,
) -> ElementOutput | ConnectionOutput | GeneratorOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
    connection: bool = False,
) -> ElementOutput | ConnectionOutput | GeneratorOutput: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
    connection: bool = False,
) -> list[ElementOutput] | list[ConnectionOutput] | list[GeneratorOutput]: ...


@overload
def read(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
    connection: bool = False,
) -> (
    ElementOutput
    | ConnectionOutput
    | GeneratorOutput
    | list[ElementOutput]
    | list[ConnectionOutput]
    | list[GeneratorOutput]
): ...


def read(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[
        Literal["csv", "petrasim", "save", "tecplot", "tough"]
    ] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
    connection: bool = False,
) -> (
    ElementOutput
    | ConnectionOutput
    | GeneratorOutput
    | list[ElementOutput]
    | list[ConnectionOutput]
    | list[GeneratorOutput]
):
    """
    Read TOUGH SAVE or output file for each time step.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Input file name or buffer.
    file_format : {'csv', 'petrasim', 'save', 'tecplot', 'tough'}, optional
        Input file format.
    labels_order : Sequence[ArrayLike], optional
        List of labels. If None, output will be assumed ordered.
    time_steps : int | Sequence[int], optional
        Time steps to read.
    connection : bool, default False
        If True, request connection data. If False and the format is inferred,
        the output type is detected from the file. Generation CSV files are
        detected even when the CSV format is specified. SAVE files return element data.

    Returns
    -------
    toughio.ElementOutput | toughio.ConnectionOutput | toughio.GeneratorOutput | list
        Output data for each time step. Generation output labels are element/source
        pairs; missing numeric values are represented by NaN.

    """
    if not (
        labels_order is None or isinstance(labels_order, (list, tuple, np.ndarray))
    ):
        raise TypeError()

    if file_format is None:
        # Guess type and format from content
        file_type, resolved_format = get_output_type(filename)

        # Otherwise, guess file format from extension
        if not resolved_format:
            if not isinstance(filename, (str, os.PathLike)):
                raise ValueError("could not infer output format from a text stream")

            resolved_format = filetype_from_filename(
                os.fspath(filename), _extension_to_filetype, ""
            )

    else:
        resolved_format = file_format

        if resolved_format not in _reader_map:
            raise ValueError()

        file_type = "element"  # By default

    if connection:
        file_type = "connection" if connection else "element"

    output = _reader_map[resolved_format](filename, file_type, labels_order, time_steps)

    if resolved_format == "save" and not isinstance(time_steps, int):
        return [output]

    return output


def write(filename, output, file_format=None, **kwargs):
    """
    Write TOUGH output file.

    Parameters
    ----------
    filename : str, pathlike or buffer
        Output file name or buffer.
    output : :class:`toughio.ElementOutput`, :class:`toughio.ConnectionOutput`, sequence of :class:`toughio.ElementOutput` or sequence of :class:`toughio.ConnectionOutput`
        Output data to export for each time step.
    file_format : {'csv', 'petrasim', 'tecplot'} or None, optional, default None
        Output file format.

    Other Parameters
    ----------------
    unit : dict or None, optional, default None
        Only if ``file_format = "tough"``. Overwrite header unit.

    """
    output = [output] if isinstance(output, Output) else output
    if not (
        isinstance(output, (list, tuple))
        and all(isinstance(out, Output) for out in output)
    ):
        raise TypeError()

    if any(isinstance(out, GeneratorOutput) for out in output):
        raise ValueError("writing generation output is not supported")

    fmt = (
        file_format
        if file_format
        else filetype_from_filename(filename, _extension_to_filetype, "tough")
    )

    return _writer_map[fmt](filename, output, **kwargs)


def get_output_type(filename):
    """Get output file type and format."""
    with open_file(filename, "r") as f:
        position = f.tell()
        line = f.readline().strip()

        if not line:
            line = f.readline().strip()
            if line.startswith("@@@@@"):
                file_format = "tough"
                file_type = "element"

            else:
                raise ValueError()

        elif line.startswith("1      @@@@@"):
            file_format = "tough"
            file_type = "element"

        elif line.startswith("INCON"):
            file_format = "save"
            file_type = "element"

        elif "=" in line:
            file_format = "tecplot"
            file_type = (
                "connection"
                if "HEAT" in line or "FLOW" in line or "VEL" in line
                else "element"
            )

        elif line.startswith("TIME"):
            file_format = "petrasim"
            file_type = "connection" if "ELEM1" in line else "element"

        else:
            fields = [field.replace('"', "").strip() for field in line.split(",")]
            header = fields[0]
            file_format = "csv"
            file_type = "connection" if header == "ELEM1" else "element"

            if header == "ELEM":
                file_format = "csv"
                file_type = "generation" if fields[1:2] == ["SOURCE"] else "element"

            elif header == "ELEM1":
                file_format = "csv"
                file_type = "connection"

            else:
                file_format = "element"
                file_type = None

        f.seek(position)

    return file_type, file_format

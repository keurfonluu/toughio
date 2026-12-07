from __future__ import annotations

import os
from typing import TYPE_CHECKING, TypeVar, overload

import numpy as np

from ..._common import filetype_from_filename, open_file, register_format
from ...core import ConnectionOutput, ElementOutput, GeneratorOutput, Output


if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Literal, Optional, TextIO

    from numpy.typing import ArrayLike

    TimeSeriesFormat = Literal["csv", "petrasim", "tecplot", "tough"]
    ElementFormat = Literal["petrasim", "tecplot", "tough"]
    OutputFormat = Literal["csv", "petrasim", "save", "tecplot", "tough"]


_extension_to_filetype = {}
_reader_map = {}
_writer_map = {}

_OutputT = TypeVar("_OutputT", ElementOutput, ConnectionOutput, GeneratorOutput)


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
    return _read(filename, file_format, labels_order, time_steps, connection=connection)


def _read(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: Optional[int | Sequence[int]],
    *,
    connection: bool = False,
    requested_type: Optional[Literal["element", "connection", "generation"]] = None,
) -> (
    ElementOutput
    | ConnectionOutput
    | GeneratorOutput
    | list[ElementOutput]
    | list[ConnectionOutput]
    | list[GeneratorOutput]
):
    if not (
        labels_order is None or isinstance(labels_order, (list, tuple, np.ndarray))
    ):
        raise TypeError()

    if file_format is None:
        # Guess type and format from content
        file_type, resolved_format = get_output_type(filename)
        detected_type = file_type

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
        detected_type = None

        if requested_type is not None and resolved_format in {
            "csv",
            "petrasim",
            "save",
        }:
            detected_type, _ = get_output_type(filename)

    if requested_type is not None:
        if resolved_format == "save" and requested_type != "element":
            raise ValueError(f"SAVE files do not contain {requested_type} output")

        if requested_type == "generation" and resolved_format != "csv":
            raise ValueError("generation output is only supported for CSV files")

        if (
            resolved_format in {"csv", "petrasim", "save"}
            and detected_type != requested_type
        ):
            raise ValueError(f"file does not contain {requested_type} output")

        file_type = requested_type

    elif connection:
        file_type = "connection" if connection else "element"

    output = _reader_map[resolved_format](filename, file_type, labels_order, time_steps)

    if resolved_format == "save" and not isinstance(time_steps, int):
        return [output]

    return output


def _read_typed(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: Optional[int | Sequence[int]],
    requested_type: Literal["element", "connection", "generation"],
    output_class: type[_OutputT],
) -> _OutputT | list[_OutputT]:
    output = _read(
        filename, file_format, labels_order, time_steps, requested_type=requested_type
    )
    if isinstance(time_steps, int) == isinstance(output, list):
        raise TypeError("reader returned an unexpected output shape")

    if isinstance(output, list):
        outputs: list[_OutputT] = []

        for item in output:
            if not isinstance(item, output_class):
                raise TypeError(f"reader returned unexpected {type(item).__name__}")

            outputs.append(item)

        return outputs

    if not isinstance(output, output_class):
        raise TypeError(f"reader returned unexpected {type(output).__name__}")
        
    return output


@overload
def read_element(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
) -> list[ElementOutput]: ...


@overload
def read_element(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
) -> ElementOutput: ...


@overload
def read_element(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
) -> ElementOutput: ...


@overload
def read_element(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
) -> ElementOutput | list[ElementOutput]: ...


def read_element(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
) -> ElementOutput | list[ElementOutput]:
    """
    Read element output, including SAVE files.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Input file name or buffer.
    file_format : {'csv', 'petrasim', 'save', 'tecplot', 'tough'}, optional
        Input file format. If omitted, detect it from the file.
    labels_order : Sequence[ArrayLike], optional
        Desired order of element labels.
    time_steps : int | Sequence[int], optional
        Time steps to read. An integer selects a single output.

    Returns
    -------
    toughio.ElementOutput | list[toughio.ElementOutput]
        Element output for the selected time steps.

    """
    return _read_typed(
        filename, file_format, labels_order, time_steps, "element", ElementOutput
    )


@overload
def read_connection(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
) -> list[ConnectionOutput]: ...


@overload
def read_connection(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
) -> ConnectionOutput: ...


@overload
def read_connection(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
) -> ConnectionOutput: ...


@overload
def read_connection(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
) -> ConnectionOutput | list[ConnectionOutput]: ...


def read_connection(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
) -> ConnectionOutput | list[ConnectionOutput]:
    """
    Read connection output.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Input file name or buffer.
    file_format : {'csv', 'petrasim', 'tecplot', 'tough'}, optional
        Input file format. If omitted, detect it from the file.
    labels_order : Sequence[ArrayLike], optional
        Accepted for compatibility; connection labels are not reordered.
    time_steps : int | Sequence[int], optional
        Time steps to read. An integer selects a single output.

    Returns
    -------
    toughio.ConnectionOutput | list[toughio.ConnectionOutput]
        Connection output for the selected time steps.

    """
    return _read_typed(
        filename, file_format, labels_order, time_steps, "connection", ConnectionOutput
    )


@overload
def read_generator(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[Sequence[int]] = None,
) -> list[GeneratorOutput]: ...


@overload
def read_generator(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    *,
    time_steps: int,
) -> GeneratorOutput: ...


@overload
def read_generator(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat],
    labels_order: Optional[Sequence[ArrayLike]],
    time_steps: int,
) -> GeneratorOutput: ...


@overload
def read_generator(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
) -> GeneratorOutput | list[GeneratorOutput]: ...


def read_generator(
    filename: str | os.PathLike | TextIO,
    file_format: Optional[OutputFormat] = None,
    labels_order: Optional[Sequence[ArrayLike]] = None,
    time_steps: Optional[int | Sequence[int]] = None,
) -> GeneratorOutput | list[GeneratorOutput]:
    """
    Read generation output from a CSV file.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Input file name or buffer.
    file_format : {'csv'}, optional
        Input file format. If omitted, detect it from the file.
    labels_order : Sequence[ArrayLike], optional
        Desired order of element/source label pairs.
    time_steps : int | Sequence[int], optional
        Time steps to read. An integer selects a single output.

    Returns
    -------
    toughio.GeneratorOutput | list[toughio.GeneratorOutput]
        Generation output for the selected time steps.

    """
    return _read_typed(
        filename, file_format, labels_order, time_steps, "generation", GeneratorOutput
    )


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


def get_output_type(
    filename: str | os.PathLike | TextIO,
) -> tuple[Optional[Literal["element", "connection", "generation"]], str]:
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

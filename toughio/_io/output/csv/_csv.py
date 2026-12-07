from __future__ import annotations

import os
from typing import TYPE_CHECKING

import numpy as np

from .._common import to_output
from ...._common import open_file
from ....core import ElementOutput


if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import TextIO

    from numpy.typing import ArrayLike

    from ....core import ConnectionOutput, GeneratorOutput


header_to_unit = {
    "ELEM": "",
    "X": "M",
    "Y": "M",
    "Z": "M",
    "PRES": "PA",
    "P": "PA",
    "TEMP": "DEC-C",
    "T": "DEC-C",
    "PCAP_GL": "PA",
    "PCAP": "PA",
    "DEN_G": "KG/M**3",
    "DG": "KG/M**3",
    "DEN_L": "KG/M**3",
    "DW": "KG/M**3",
    "ELEM1": "",
    "ELEM2": "",
    "HEAT": "W",
    "FLOW": "KG/S",
    "FLOW_G": "KG/S",
    "FLOW_L": "KG/S",
}


def read(
    filename: str | os.PathLike | TextIO,
    file_type: str,
    labels_order: Sequence[ArrayLike] | None = None,
    time_steps: int | Sequence[int] | None = None,
) -> (
    ElementOutput
    | ConnectionOutput
    | GeneratorOutput
    | list[ElementOutput | ConnectionOutput | GeneratorOutput]
):
    """
    Read OUTPUT_{ELEME, CONNE, GENER}.csv.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Input file name or buffer.
    file_type : str
        Input type: ``"element"``, ``"connection"``, or ``"generation"``.
    labels_order : Sequence[ArrayLike], optional
        Desired order of element labels or generator element/source pairs.
    time_steps : int | Sequence[int], optional
        Time steps to read. If None, all time steps are read.

    Returns
    -------
    toughio.ElementOutput | toughio.ConnectionOutput | toughio.GeneratorOutput | list
        A single output for an integer time step, otherwise a list of outputs.
        Missing generation data is represented by NaN.

    """
    return_list = not isinstance(time_steps, int)
    selected_time_steps = None

    if time_steps is not None:
        indices = [time_steps] if isinstance(time_steps, int) else time_steps

        if any(i < 0 for i in indices):
            n_steps = _count_time_steps(filename)
            indices = [i if i >= 0 else n_steps + i for i in indices]

        selected_time_steps = set(indices)

    with open_file(filename, "r") as f:
        file_type, headers, times, labels, data = _read_csv(
            f, file_type, selected_time_steps
        )

    return to_output(
        file_type,
        labels_order,
        headers,
        times,
        labels,
        data,
        return_list,
    )


def _read_csv(
    f: TextIO, file_type: str, time_steps: set[int] | None = None
) -> tuple[
    str,
    list[str],
    list[float | None],
    list[list[str | list[str]]],
    list[list[list[float]]],
]:
    """Read CSV table."""
    # Read header
    line = f.readline().replace('"', "")
    fields = [field.strip() for field in line.split(",")]

    if fields[:2] == ["ELEM", "SOURCE"]:
        if file_type == "connection":
            raise ValueError("generation output cannot be read as connection output")

        file_type = "generation"

    ilab = 1 if file_type == "element" else 2
    headers = fields[ilab:]

    # Skip second line (unit)
    line = f.readline()

    # Check third line (does it start with TIME?)
    if line.split(",")[0].replace('"', "").strip() in {"", "()"}:
        line = f.readline()
        single = not line.startswith('"TIME [sec]')

    else:
        single = False

    # Read data
    t_step = 0 if single else -1
    times: list[float | None] = [None] if single else []
    labels: list[list[str | list[str]]] = [[]] if single else []
    data: list[list[list[float]]] = [[]] if single else []

    while line:
        fields = line.split(",")

        # Time step
        if fields[0].startswith('"TIME [sec]'):
            t_step += 1

            if time_steps is not None and t_step > max(time_steps):
                break

            if time_steps is None or t_step in time_steps:
                time = fields[0].replace('"', "").split()
                times.append(float(time[-1]))
                labels.append([])
                data.append([])

        # Output
        elif time_steps is None or t_step in time_steps:
            if ilab == 1:
                labels[-1].append(fields[0].replace('"', "").strip())

            else:
                labels[-1].append([l.replace('"', "").strip() for l in fields[:ilab]])

            values = [value.strip() for value in fields[ilab:]]

            if file_type == "generation":
                if len(fields) < ilab or len(values) > len(headers):
                    raise ValueError("invalid generation output row")

                values = [value.strip('"').strip() for value in values]
                values.extend([""] * (len(headers) - len(values)))
                data[-1].append(
                    [_float(value) if value else np.nan for value in values]
                )

            else:
                data[-1].append([_float(value) for value in values])

        line = f.readline()

    return file_type, headers, times, labels, data


def write(
    filename: str | os.PathLike | TextIO,
    output: Sequence[ElementOutput | ConnectionOutput],
    unit: dict[str, str] | None = None,
) -> None:
    """
    Write OUTPUT_{ELEME, CONNE}.csv.

    Parameters
    ----------
    filename : str | PathLike | TextIO
        Output file name or buffer.
    output : Sequence[toughio.ElementOutput | toughio.ConnectionOutput]
        Output data for each time step.
    unit : dict[str, str], optional
        Units to override for individual data fields.

    """
    if not (unit is None or isinstance(unit, dict)):
        raise TypeError()

    out = output[-1]
    headers = ["ELEM"] if isinstance(out, ElementOutput) else ["ELEM1", "ELEM2"]
    headers += ["X"] if "X" in out.data else []
    headers += ["Y"] if "Y" in out.data else []
    headers += ["Z"] if "Z" in out.data else []
    headers += [k for k in out.data if k not in {"X", "Y", "Z"}]

    with open_file(filename, "w") as f:
        _write_csv(f, output, headers, unit)


def _write_csv(
    f: TextIO,
    output: Sequence[ElementOutput | ConnectionOutput],
    headers: Sequence[str],
    unit: dict[str, str] | None = None,
) -> None:
    """Write CSV table."""
    header_to_unit_ = header_to_unit.copy()

    if unit is not None:
        header_to_unit_.update(unit)

    # Headers
    units = [
        header_to_unit_[header] if header in header_to_unit_ else "-"
        for header in headers
    ]
    f.write(",".join(f'"{header:>18}"' for header in headers) + "\n")
    f.write(",".join(f'"{f"({unit})":>18}"' for unit in units) + "\n")

    # Data
    formats = [
        '"{:>18}"' if header.startswith("ELEM") else "{:20.12e}" for header in headers
    ]
    for out in output:
        if out.time is None:
            raise TypeError("cannot write CSV output without a time")

        if out.labels is None:
            raise TypeError("cannot write CSV output without labels")

        # Time step
        f.write(f'"TIME [sec]  {out.time:.8e}"\n')

        # Table
        for i, label in enumerate(out.labels):
            record = [label] if isinstance(label, str) else [l for l in label]
            record += [out.data[k][i] for k in headers if not k.startswith("ELEM")]
            line = (
                ",".join(
                    fmt.format(rec) if rec is not None else fmt.format(0.0)
                    for fmt, rec in zip(formats, record)
                )
                + "\n"
            )
            f.write(line)


def _count_time_steps(filename: str | os.PathLike | TextIO) -> int:
    """Count the number of time steps."""
    with open_file(filename, "r") as f:
        position = f.tell()
        count = 0

        for line in f:
            count += int(line.startswith('"TIME [sec]'))

        f.seek(position)

    return count


def _float(s: str) -> float:
    """Convert variable string to float."""
    try:
        return float(s.replace("d", "e"))

    except ValueError:
        # It's probably something like "0.0001-001"
        significand, exponent = s[:-4], s[-4:]

        return float(f"{significand}e{exponent}")

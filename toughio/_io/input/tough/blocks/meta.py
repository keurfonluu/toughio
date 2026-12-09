from __future__ import annotations

from typing import Any, TextIO

import numpy as np
import tomli_w

from .....core import DataBlock, FileIterator


try:
    import tomllib

except ImportError:  # Python < 3.11
    import tomli as tomllib


class META(DataBlock):
    """
    User metadata block.

    Written after ENDCY so that it is ignored by TOUGH.
    Records are 'key = value' pairs in TOML format.
    Block ends at the first empty record or at the end of the file.

    """

    name = "META"
    formats = {}

    def __init__(self, *args, **kwargs):
        """Initialize META block."""
        super().__init__(*args, **kwargs)

        # The empty record after the block marks its end (see _read)
        self._space_between_blocks = True

    def _read(self, f: FileIterator | TextIO | str, *args, **kwargs) -> dict:
        """Read META block data."""
        lines = []

        while True:
            try:
                line = f.next()

            except StopIteration:
                break

            if not line.strip():
                break

            lines.append(line)

        meta = tomllib.loads("".join(lines))

        return {"meta": meta} if meta else {}

    def _write(self, parameters: dict, *args, **kwargs) -> list[str]:
        """Write META block data."""
        meta = {str(key): to_toml(value) for key, value in parameters["meta"].items()}

        return tomli_w.dumps(meta).splitlines(keepends=True)

    def _write_conditions(self, parameters: dict, *args, **kwargs) -> bool:
        """Check if META block should be written."""
        return bool(parameters.get("meta"))


def to_toml(value: Any) -> Any:
    """Convert a META value to a TOML serializable value."""
    if isinstance(value, dict):
        # Tables would be written with empty lines that end the block
        raise TypeError("META values cannot be dictionaries")

    if isinstance(value, (np.ndarray, np.generic)):
        value = value.tolist()

    if isinstance(value, (list, tuple)):
        return [to_toml(v) for v in value]

    return value

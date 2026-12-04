from __future__ import annotations

from typing import TextIO

from .....core import DataBlock, FileIterator


class META(DataBlock):
    """
    User metadata block.

    Written after ENDCY so that it is ignored by TOUGH.
    Each record is a 'key: value' pair (split at the first colon).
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
        meta = {}

        while True:
            try:
                line = f.next().strip()

            except StopIteration:
                break

            if not line:
                break

            key, sep, value = line.partition(":")
            key = key.strip()

            if not (sep and key):
                raise ValueError(f"invalid META record '{line}'")

            meta[key] = value.strip()

        return {"meta": meta} if meta else {}

    def _write(self, parameters: dict, *args, **kwargs) -> list[str]:
        """Write META block data."""
        out = []

        for key, value in parameters["meta"].items():
            key = str(key).strip()
            value = str(value).strip()

            if not key or ":" in key or "\n" in key or "\n" in value:
                raise ValueError(f"invalid META entry '{key}'")

            out.append(f"{key}: {value}\n")

        return out

    def _write_conditions(self, parameters: dict, *args, **kwargs) -> bool:
        """Check if META block should be written."""
        return bool(parameters.get("meta"))

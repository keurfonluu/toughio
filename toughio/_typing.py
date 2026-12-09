from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Tuple, TypeAlias, Union

import numpy as np
from numpy.typing import NDArray


VectorLike: TypeAlias = Union[
    Sequence[Union[int, float]],
    NDArray[Union[np.integer[Any], np.floating[Any]]],
]
MatrixLike: TypeAlias = Union[
    Sequence[Sequence[Union[int, float]]],
    np.ndarray[
        Tuple[int, int],
        np.dtype[Union[np.integer[Any], np.floating[Any]]],
    ],
]

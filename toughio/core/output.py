from __future__ import annotations

import os
from abc import ABC, abstractmethod
from collections.abc import Sized
from typing import TYPE_CHECKING, overload

import numpy as np

from .mesh import Mesh


if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Any, Optional

    from numpy.typing import ArrayLike, NDArray


class Output(ABC):
    """
    Base class for output data.

    Parameters
    ----------
    data : dict
        Data arrays.
    time : scalar, optional
        Time step (in seconds).
    labels : ArrayLike, optional
        Labels of elements.

    """

    __name__: str = "Output"
    __qualname__: str = "toughio.Output"

    def __init__(
        self,
        data: dict,
        time: Optional[float] = None,
        labels: Optional[ArrayLike] = None,
    ) -> None:
        """Initialize an output."""
        self.time = time
        self.data = data
        self.labels = labels

    @abstractmethod
    def __getitem__(self, *args: Any, **kwargs: Any) -> dict | Output | None:
        """Slice an output."""
        if self.labels is None:
            raise AttributeError("could not slice output with no labels")

    @abstractmethod
    def index(self, label: str, *args: Any, **kwargs: Any) -> int | None:
        """Get index of element or connection."""
        if self.labels is None:
            raise AttributeError("could not find labels")

    @property
    def n_data(self) -> int:
        """Return number of data points."""
        return len(self.data[list(self.data)[0]])

    @property
    def time(self) -> float | None:
        """Return time step (in seconds)."""
        return self._time

    @time.setter
    def time(self, value: float | None) -> None:
        """Set time step."""
        self._time = value

    @property
    def data(self) -> dict:
        """Return data arrays."""
        return self._data

    @data.setter
    def data(self, value: dict) -> None:
        """Set data arrays."""
        self._data = value

    @property
    def labels(self) -> NDArray | None:
        """Return labels."""
        return self._labels

    @labels.setter
    def labels(self, value: ArrayLike | None) -> None:
        """Set labels."""
        if value is not None:
            if not isinstance(value, Sized):
                raise TypeError("labels must be sized")

            if len(value) != self.n_data:
                raise ValueError()

            self._labels = np.asarray(value)

        else:
            self._labels = None


class ElementOutput(Output):
    """
    Element output data.

    Parameters
    ----------
    data : dict
        Data arrays.
    time : scalar, optional
        Time step (in seconds).
    labels : ArrayLike, optional
        Labels of elements.

    """

    __name__: str = "ElementOutput"
    __qualname__: str = "toughio.ElementOutput"

    def __init__(
        self,
        data: dict,
        time: Optional[float] = None,
        labels: Optional[ArrayLike] = None,
    ) -> None:
        """Initialize an element output."""
        super().__init__(data=data, time=time, labels=labels)

    def __getitem__(
        self,
        islice: int | str | slice | Sequence[int | str] | NDArray,
    ) -> dict | ElementOutput:
        """
        Slice an element output.

        Parameters
        ----------
        islice : int | str | slice | Sequence[int | str] | NDArray
            Indices or labels of elements to slice.

        Returns
        -------
        dict | toughio.ElementOutput
            Sliced element outputs.

        """
        super().__getitem__()

        labels = self.labels
        assert labels is not None

        if isinstance(islice, slice):
            indices = np.arange(self.n_data)[islice]

        elif np.ndim(islice) == 0:
            index = self.index(islice) if isinstance(islice, str) else islice
            return {k: v[index] for k, v in self.data.items()}

        elif np.ndim(islice) == 1:
            indices = [
                self.index(i) if isinstance(i, str) else i
                for i in np.asarray(islice, dtype=object)
            ]

        else:
            raise ValueError()

        return ElementOutput(
            data={k: v[indices] for k, v in self.data.items()},
            time=self.time,
            labels=[labels[i] for i in indices],
        )

    def index(self, label: str) -> int:
        """
        Get index of element.

        Parameters
        ----------
        label : str
            Label of element.

        Returns
        -------
        int
            Index of element.

        """
        super().index(label)

        labels = self.labels
        assert labels is not None

        return int(np.flatnonzero(labels == label)[0])


class GeneratorOutput(Output):
    """
    Generator output data.

    Parameters
    ----------
    data : dict
        Data arrays.
    time : scalar, optional
        Time step (in seconds).
    labels : ArrayLike, optional
        Pairs of element and source labels.

    """

    __name__: str = "GeneratorOutput"
    __qualname__: str = "toughio.GeneratorOutput"

    def __init__(
        self,
        data: dict,
        time: Optional[float] = None,
        labels: Optional[ArrayLike] = None,
    ) -> None:
        super().__init__(data=data, time=time, labels=labels)

        if self.labels is not None and (
            self.labels.ndim != 2 or self.labels.shape[1] != 2
        ):
            raise ValueError("generation labels must be pairs of element and source")

    @overload
    def __getitem__(self, islice: int | tuple[str, str]) -> dict: ...

    @overload
    def __getitem__(self, islice: str | slice | list[list[str]]) -> GeneratorOutput: ...

    @overload
    def __getitem__(
        self,
        islice: int | str | slice | Sequence[int | Sequence[str]] | NDArray,
    ) -> dict | GeneratorOutput: ...

    def __getitem__(
        self,
        islice: int | str | slice | Sequence[int | Sequence[str]] | NDArray,
    ) -> dict | GeneratorOutput:
        """
        Slice a generator output.

        Parameters
        ----------
        islice : int | str | slice | Sequence[int | Sequence[str]] | NDArray
            Index, generator label, slice, or element/source pair(s) to select.

        Returns
        -------
        dict | toughio.GeneratorOutput
            Sliced generator outputs.

        """
        super().__getitem__()

        labels = self.labels
        assert labels is not None

        if isinstance(islice, slice):
            indices = np.arange(self.n_data)[islice]

        elif isinstance(islice, str):
            indices = np.flatnonzero(labels[:, 0] == islice)

        elif np.ndim(islice) == 0:
            return {k: v[islice] for k, v in self.data.items()}

        elif np.shape(islice) == (2,) and all(
            isinstance(label, str) for label in np.asarray(islice, dtype=object)
        ):
            element, source = np.asarray(islice, dtype=object)
            assert isinstance(element, str) and isinstance(source, str)
            index = self.index(element, source)

            return {k: v[index] for k, v in self.data.items()}

        elif np.ndim(islice) == 1:
            indices = np.asarray(islice)

            if not len(indices):
                indices = np.array([], dtype=int)

        elif np.ndim(islice) == 2:
            pairs = np.asarray(islice, dtype=object)

            if pairs.shape[1] != 2 or not all(
                isinstance(label, str) for label in pairs.flat
            ):
                raise ValueError("generation indices must be element/source pairs")

            indices = [self.index(element, source) for element, source in pairs]

        else:
            raise ValueError("invalid generation output index")

        return GeneratorOutput(
            data={k: v[indices] for k, v in self.data.items()},
            time=self.time,
            labels=labels[indices],
        )

    def index(self, label: str, source: str) -> int:
        """
        Get index of generator.

        Parameters
        ----------
        label : str
            Generator label.
        source : str
            Source label.

        Returns
        -------
        int
            Index of the generator.

        """
        super().index(label)
        labels = self.labels
        assert labels is not None

        indices = np.flatnonzero((labels[:, 0] == label) & (labels[:, 1] == source))

        if not len(indices):
            raise ValueError(f"generation label {(label, source)!r} not found")

        return int(indices[0])


class ConnectionOutput(Output):
    """
    Connection output data.

    Parameters
    ----------
    data : dict
        Data arrays.
    time : scalar, optional
        Time step (in seconds).
    labels : ArrayLike, optional
        Labels of connections.

    """

    __name__: str = "ConnectionOutput"
    __qualname__: str = "toughio.ConnectionOutput"

    def __init__(
        self,
        data: dict,
        time: Optional[float] = None,
        labels: Optional[ArrayLike] = None,
    ) -> None:
        """Initialize a connection output."""
        super().__init__(data=data, time=time, labels=labels)

    @overload
    def __getitem__(
        self, islice: str | slice | list[list[str]]
    ) -> ConnectionOutput: ...

    @overload
    def __getitem__(self, islice: int) -> dict: ...

    @overload
    def __getitem__(
        self,
        islice: int | str | slice | Sequence[int | str | Sequence[str]] | NDArray,
    ) -> dict | ConnectionOutput: ...

    def __getitem__(
        self,
        islice: int | str | slice | Sequence[int | str | Sequence[str]] | NDArray,
    ) -> dict | ConnectionOutput:
        """
        Slice a connection output.

        Parameters
        ----------
        islice : int | str | slice | Sequence[int | str | Sequence[str]] | NDArray
            Indices or labels of connections to slice.

        Returns
        -------
        dict | toughio.ConnectionOutput
            Sliced connection outputs.

        """
        super().__getitem__()

        labels = self.labels
        assert labels is not None

        if isinstance(islice, slice):
            indices = np.arange(self.n_data)[islice]

        elif isinstance(islice, str):
            indices = np.flatnonzero((labels == islice).any(axis=1))

        elif np.ndim(islice) == 0:
            return {k: v[islice] for k, v in self.data.items()}

        elif np.shape(islice) == (2,) and all(
            isinstance(i, str) for i in np.asarray(islice, dtype=object)
        ):
            pair = np.asarray(islice, dtype=object)
            index = self.index(*pair)

            return {k: v[index] for k, v in self.data.items()}

        elif np.ndim(islice) == 1:
            indices = [
                self.index(i) if isinstance(i, str) else i
                for i in np.asarray(islice, dtype=object)
            ]

        elif np.ndim(islice) == 2:
            indices = [
                self.index(*i) if np.ndim(i) == 1 else i
                for i in np.asarray(islice, dtype=object)
            ]

        else:
            raise ValueError()

        return ConnectionOutput(
            data={k: v[indices] for k, v in self.data.items()},
            time=self.time,
            labels=labels[indices],
        )

    def index(self, label: str, label2: Optional[str] = None) -> int:
        """
        Get index of connection.

        Parameters
        ----------
        label : str
            Label of connection or label of first element of connection.
        label2 : str, optional
            Label of second element of connection (if *label* is the label of the first element).

        Returns
        -------
        int
            Index of connection.

        """
        super().index(label)
        output_labels = self.labels
        assert output_labels is not None

        labels = ["".join(label) for label in output_labels]

        if label2 is not None:
            label = f"{label}{label2}"

        return labels.index(label)

    def to_element(
        self,
        mesh: Mesh | dict | str | os.PathLike,
        linear_data: Optional[Sequence[str]] = None,
        ignore_elements: Optional[Sequence[str]] = None,
    ) -> ElementOutput:
        """
        Project connection data to element centers.

        Parameters
        ----------
        mesh : toughio.Mesh | dict | PathLike
            Mesh or file name.
        linear_data : Sequence[str], optional
            Data keys corresponding to linear quantities. Linear quantities (e.g., Darcy's velocity) are not scaled by the interface area.
        ignore_elements : Sequence[str], optional
            Labels of elements to ignore.

        Returns
        -------
        toughio.ElementOutput
            Element output with projected data.

        References
        ----------
        .. [1] Painter, S. L., Gable, C. W., and Kelkar, S. (2012). "Pathline tracing on fully unstructured control-volume grids". Computational Geosciences, 16(4), 1125-1134

        """
        from .. import read_input

        if isinstance(mesh, (str, os.PathLike)):
            mesh_data = read_input(mesh, file_format="tough", blocks=["ELEME", "CONNE"])

        elif isinstance(mesh, Mesh):
            mesh_data = mesh.to_tough()

        else:
            mesh_data = mesh

        linear_data_keys = (
            list(linear_data)
            if linear_data is not None
            else {"VEL_L", "VEL_G", "V(LIQ.)", "V(GAS)"}
        )
        ignored = set(ignore_elements) if ignore_elements is not None else set()
        centers = {
            k: np.asarray(v["center"])
            for k, v in mesh_data["elements"].items()
            if k not in ignored
        }
        face_areas = {
            k: v["interface_area"] for k, v in mesh_data["connections"].items()
        }
        labels = list(centers)

        # Gather all data to build linear systems to solve
        connections = {
            label: {
                "index": [],
                "areas": [],
                "normals": [],
            }
            for label in labels
        }

        output_labels = self.labels

        if output_labels is None:
            raise TypeError("cannot project connection output without labels")

        for i, (l1, l2) in enumerate(output_labels):
            if l1 in ignored or l2 in ignored:
                continue

            area = face_areas[f"{l1}{l2}"]
            normal = centers[l1] - centers[l2]
            normal /= np.linalg.norm(normal)

            connections[l1]["index"].append(i)
            connections[l1]["areas"].append(area)
            connections[l1]["normals"].append(normal)

            connections[l2]["index"].append(i)
            connections[l2]["areas"].append(area)
            connections[l2]["normals"].append(normal)

        connections = [
            {k: np.array(v) for k, v in connection.items()}
            for connection in connections.values()
        ]

        # Identify linear and volumetric data
        data = np.vstack(list(self.data.values()))
        linear, volume = [], []

        for i, k in enumerate(self.data):
            if k in linear_data_keys:
                linear.append(i)

            else:
                volume.append(i)

        data_linear = data[linear]
        data_volume = data[volume]

        # Approximate connection data
        Q = np.zeros((len(centers), 3, len(data)))

        for i, connection in enumerate(connections):
            if linear:
                G = connection["normals"]
                Q[i][:, linear] = (
                    np.linalg.pinv(G.T @ G)
                    @ G.T
                    @ data_linear[:, connection["index"]].T
                )

            if volume:
                G = connection["areas"][:, np.newaxis] * connection["normals"]
                Q[i][:, volume] = (
                    np.linalg.pinv(G.T @ G)
                    @ G.T
                    @ data_volume[:, connection["index"]].T
                )

        return ElementOutput(
            data={
                k: v
                for k, v in zip(self.data, Q.transpose((2, 0, 1)))
                if k not in {"X", "Y", "Z"}
            },
            time=self.time,
            labels=labels,
        )

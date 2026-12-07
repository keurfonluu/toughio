from __future__ import annotations

from typing import TYPE_CHECKING, overload

import numpy as np


if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Literal

    from numpy.typing import ArrayLike, NDArray


@overload
def compressibility(
    pressure: float,
    density: Literal["water"] = "water",
    eps: float = 100.0,
    *,
    temperature: float = 25.0,
) -> float: ...


@overload
def compressibility(
    pressure: ArrayLike,
    density: Literal["brine", "water"] | Callable = "water",
    eps: float = 100.0,
    *args,
    **kwargs,
) -> float | NDArray: ...


def compressibility(
    pressure: ArrayLike,
    density: Literal["brine", "water"] | Callable = "water",
    eps: float = 100.0,
    *args,
    **kwargs,
) -> float | NDArray:
    """
    Calculate the isothermal compressibility.

    Parameters
    ----------
    pressure : ArrayLike
        Pressure(s) (in Pa).
    density : {'brine', 'water'} | Callable, default 'water'
        Density function or identifier.
    eps : float, default 100.0
        Pressure increment for numerical derivative (in Pa).
    *args, **kwargs
        Additional arguments for the density function.

    Returns
    -------
    float or NDArray
        Isothermal compressibility (in 1/Pa). A scalar result is returned as a
        float; array-valued density arguments can produce an array by broadcasting.

    """
    from . import brine, water

    if isinstance(density, str):
        if density == "brine":
            density = brine.density

        elif density == "water":
            density = water.density

        else:
            raise ValueError(f"invalid density function '{density}'")

    pressure = np.asanyarray(pressure)
    rho = lambda p: density(*args, pressure=p, **kwargs)
    drhodP = (rho(pressure + eps) - rho(pressure - eps)) / (2.0 * eps)
    out = drhodP / rho(pressure)

    return float(out) if np.ndim(out) == 0 else out


def conductivity_to_permeability(
    conductivity: ArrayLike,
    temperature: ArrayLike = 25.0,
    pressure: ArrayLike = 101325.0,
    gravity: ArrayLike = 9.80665,
) -> NDArray:
    """
    Convert hydraulic conductivity to intrinsic permeability.

    Parameters
    ----------
    conductivity : ArrayLike
        Hydraulic conductivity (in m/s).
    temperature : ArrayLike, default 25.0
        Temperature(s) (in °C).
    pressure : ArrayLike, default 101325.0
        Pressure(s) (in Pa).
    gravity : ArrayLike, default 9.80665
        Gravitational acceleration (in m/s²).

    Returns
    -------
    NDArray
        Intrinsic permeability (in m²).

    """
    from .water import density, viscosity

    conductivity = np.asanyarray(conductivity)
    rho = density(temperature, pressure)
    eta = viscosity(temperature, pressure)

    return conductivity * eta / (rho * gravity)


@overload
def thermal_expansion_coefficient(
    temperature: float,
    density: Literal["water"] = "water",
    eps: float = 1.0e-8,
    *,
    pressure: float = 101325.0,
) -> float: ...


@overload
def thermal_expansion_coefficient(
    temperature: ArrayLike,
    density: Literal["brine", "water"] | Callable = "water",
    eps: float = 1.0e-8,
    *args,
    **kwargs,
) -> float | NDArray: ...


def thermal_expansion_coefficient(
    temperature: ArrayLike,
    density: Literal["brine", "water"] | Callable = "water",
    eps: float = 1.0e-8,
    *args,
    **kwargs,
) -> float | NDArray:
    """
    Calculate the coefficient(s) of thermal expansion.

    Parameters
    ----------
    temperature : ArrayLike
        Temperature(s) (in °C).
    density : {'brine', 'water'} | Callable, default 'water'
        Density function or identifier.
    pressure : float, default 101325.0
        Reference pressure (in Pa).
    eps : float, default 1.0e-8
        Temperature increment for numerical derivative.
    *args, **kwargs
        Additional arguments for the density function.

    Returns
    -------
    float or NDArray
        Coefficient(s) of thermal expansion (in 1/°C). A scalar result is
        returned as a float; array-valued density arguments can produce an array
        by broadcasting.

    """
    from . import brine, water

    if isinstance(density, str):
        if density == "brine":
            density = brine.density

        elif density == "water":
            density = water.density

        else:
            raise ValueError(f"invalid density function '{density}'")

    temperature = np.asanyarray(temperature)
    rho = lambda temp: density(temp, *args, **kwargs)
    drhodT = (rho(temperature + eps) - rho(temperature - eps)) / (2.0 * eps)
    out = -drhodT / rho(temperature)

    return float(out) if np.ndim(out) == 0 else out

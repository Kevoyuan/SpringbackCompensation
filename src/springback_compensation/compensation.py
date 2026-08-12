"""Pure numerical operations used by the compensation workflow.

The functions in this module deliberately have no CAD, mesh, or GUI dependency.
This keeps the central research method testable independently of AutoForm, Vedo,
and OpenCascade.
"""

from __future__ import annotations

from enum import Enum

import numpy as np
from numpy.typing import ArrayLike, NDArray


FloatArray = NDArray[np.float64]


class AggregationStrategy(str, Enum):
    """How an ensemble of noisy FE simulations is reduced to one surface."""

    MEAN = "mean"
    MEDIAN = "median"
    MAX = "max"


def _points(values: ArrayLike, *, name: str) -> FloatArray:
    points = np.asarray(values, dtype=float)
    if points.ndim != 2 or points.shape[1] != 3:
        raise ValueError(f"{name} must have shape (n, 3); got {points.shape}")
    if not np.all(np.isfinite(points)):
        raise ValueError(f"{name} must contain only finite values")
    return points


def aggregate_control_points(
    simulations: ArrayLike,
    target: ArrayLike,
    strategy: AggregationStrategy | str = AggregationStrategy.MEAN,
) -> FloatArray:
    """Aggregate matching control points from multiple FE simulations.

    ``max`` selects, independently at every control-point location, the simulated
    point with the largest Euclidean deviation from the target. This matches the
    strategy described in the thesis and is not an element-wise maximum.
    """

    samples = np.asarray(simulations, dtype=float)
    target_points = _points(target, name="target")
    if samples.ndim != 3 or samples.shape[2] != 3:
        raise ValueError(
            f"simulations must have shape (samples, points, 3); got {samples.shape}"
        )
    if samples.shape[0] == 0:
        raise ValueError("simulations must contain at least one sample")
    if samples.shape[1:] != target_points.shape:
        raise ValueError("simulations and target must contain matching control points")
    if not np.all(np.isfinite(samples)):
        raise ValueError("simulations must contain only finite values")

    try:
        selected = AggregationStrategy(strategy)
    except ValueError as exc:
        choices = ", ".join(item.value for item in AggregationStrategy)
        raise ValueError(f"strategy must be one of: {choices}") from exc

    if selected is AggregationStrategy.MEAN:
        return np.mean(samples, axis=0)
    if selected is AggregationStrategy.MEDIAN:
        return np.median(samples, axis=0)

    distances = np.linalg.norm(samples - target_points[None, :, :], axis=2)
    sample_indices = np.argmax(distances, axis=0)
    point_indices = np.arange(target_points.shape[0])
    return samples[sample_indices, point_indices]


def beta_weights(normalized_deviation: ArrayLike, order: int = 5) -> FloatArray:
    """Return the thesis' smooth deviation-adaptive beta weighting.

    Input values represent ``local deviation / global maximum deviation`` and
    are clipped to [0, 1]. Orders 1, 3, and 5 are common smoothstep variants;
    the research workflow uses order 5.
    """

    values = np.asarray(normalized_deviation, dtype=float)
    if not np.all(np.isfinite(values)):
        raise ValueError("normalized_deviation must contain only finite values")
    x = np.clip(values, 0.0, 1.0)
    if order == 1:
        return x
    if order == 3:
        return x * x * (3.0 - 2.0 * x)
    if order == 5:
        return x**3 * (x * (x * 6.0 - 15.0) + 10.0)
    raise ValueError("order must be 1, 3, or 5")


def normalized_deviation(deviation: ArrayLike) -> FloatArray:
    """Normalize non-negative deviations without dividing by zero."""

    values = np.asarray(deviation, dtype=float)
    if not np.all(np.isfinite(values)) or np.any(values < 0.0):
        raise ValueError("deviation values must be finite and non-negative")
    if values.size == 0:
        raise ValueError("deviation must not be empty")
    maximum = float(np.max(values))
    return np.zeros_like(values) if maximum == 0.0 else values / maximum


def compensate_control_points(
    target: ArrayLike,
    current_tool: ArrayLike,
    simulated_part: ArrayLike,
    *,
    alpha: float,
    beta: ArrayLike | float = 1.0,
    normals: ArrayLike | None = None,
) -> tuple[FloatArray, FloatArray, FloatArray]:
    """Calculate the control points for the next tool iteration.

    The raw deviation is ``simulated_part - target``. Its inverse, scaled by the
    compensation factor ``alpha`` and local ``beta`` values, is applied to the
    current tool. When target-surface normals are supplied, only the signed
    normal component is compensated.
    """

    target_points = _points(target, name="target")
    tool_points = _points(current_tool, name="current_tool")
    simulated_points = _points(simulated_part, name="simulated_part")
    if target_points.shape != tool_points.shape or target_points.shape != simulated_points.shape:
        raise ValueError("target, current_tool, and simulated_part must have equal shapes")
    if not np.isfinite(alpha) or not 0.0 < alpha <= 1.0:
        raise ValueError("alpha must be finite and in the interval (0, 1]")

    local_beta = np.asarray(beta, dtype=float)
    try:
        local_beta = np.broadcast_to(local_beta, (target_points.shape[0],))
    except ValueError as exc:
        raise ValueError("beta must be scalar or contain one value per control point") from exc
    if not np.all(np.isfinite(local_beta)) or np.any((local_beta < 0.0) | (local_beta > 1.0)):
        raise ValueError("beta values must be finite and in the interval [0, 1]")

    deviation = simulated_points - target_points
    effective_deviation = deviation
    if normals is not None:
        normal_vectors = _points(normals, name="normals")
        if normal_vectors.shape != target_points.shape:
            raise ValueError("normals must contain one vector per control point")
        lengths = np.linalg.norm(normal_vectors, axis=1)
        if np.any(lengths == 0.0):
            raise ValueError("normal vectors must have non-zero length")
        unit_normals = normal_vectors / lengths[:, None]
        signed_distance = np.sum(deviation * unit_normals, axis=1)
        effective_deviation = signed_distance[:, None] * unit_normals

    compensation = -alpha * local_beta[:, None] * effective_deviation
    return tool_points + compensation, compensation, deviation

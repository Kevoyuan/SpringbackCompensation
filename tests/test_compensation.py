import numpy as np
import pytest

from springback_compensation import (
    aggregate_control_points,
    beta_weights,
    compensate_control_points,
    normalized_deviation,
)


def test_mean_and_median_aggregate_matching_control_points():
    target = np.zeros((2, 3))
    simulations = np.array(
        [
            [[1, 0, 0], [0, 3, 0]],
            [[3, 0, 0], [0, 1, 0]],
            [[20, 0, 0], [0, 2, 0]],
        ]
    )

    np.testing.assert_allclose(
        aggregate_control_points(simulations, target, "mean"),
        [[8, 0, 0], [0, 2, 0]],
    )
    np.testing.assert_allclose(
        aggregate_control_points(simulations, target, "median"),
        [[3, 0, 0], [0, 2, 0]],
    )


def test_max_selects_farthest_sample_for_each_point():
    target = np.zeros((2, 3))
    simulations = np.array(
        [
            [[1, 0, 0], [0, 4, 0]],
            [[3, 0, 0], [0, 2, 0]],
        ]
    )

    np.testing.assert_allclose(
        aggregate_control_points(simulations, target, "max"),
        [[3, 0, 0], [0, 4, 0]],
    )


def test_beta_weights_are_bounded_and_monotonic():
    weights = beta_weights([-1, 0, 0.25, 0.5, 0.75, 1, 2])

    assert weights[0] == weights[1] == 0
    assert weights[-1] == weights[-2] == 1
    assert np.all(np.diff(weights) >= 0)
    assert weights[3] == pytest.approx(0.5)


def test_normalized_deviation_handles_converged_surface():
    np.testing.assert_array_equal(normalized_deviation([0, 0, 0]), [0, 0, 0])
    np.testing.assert_allclose(normalized_deviation([0, 2, 4]), [0, 0.5, 1])


def test_compensation_uses_inverse_normal_deviation():
    target = [[0, 0, 0], [0, 0, 0]]
    tool = [[10, 0, 0], [0, 10, 0]]
    simulated = [[2, 3, 0], [0, 4, 5]]
    normals = [[1, 0, 0], [0, 1, 0]]

    compensated, vectors, raw = compensate_control_points(
        target,
        tool,
        simulated,
        alpha=0.5,
        beta=[1.0, 0.5],
        normals=normals,
    )

    np.testing.assert_allclose(raw, simulated)
    np.testing.assert_allclose(vectors, [[-1, 0, 0], [0, -1, 0]])
    np.testing.assert_allclose(compensated, [[9, 0, 0], [0, 9, 0]])


@pytest.mark.parametrize("alpha", [0, -0.1, 1.1, np.nan])
def test_compensation_rejects_invalid_alpha(alpha):
    with pytest.raises(ValueError, match="alpha"):
        compensate_control_points([[0, 0, 0]], [[0, 0, 0]], [[1, 0, 0]], alpha=alpha)

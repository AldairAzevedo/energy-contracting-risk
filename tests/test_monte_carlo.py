"""Testes da geração de cenários."""

import numpy as np

from src.pipelines.monte_carlo import SimulationConfig, generate_paths

_CONFIG = SimulationConfig()


def test_paths_are_reproducible_and_have_expected_shape() -> None:
    first, second = (generate_paths(_CONFIG, 100.0) for _ in range(2))
    assert first.spot.shape == first.demand.shape == (100, 5)
    np.testing.assert_array_equal(first.spot, second.spot)
    np.testing.assert_array_equal(first.demand, second.demand)


def test_paths_follow_the_rounding_rules() -> None:
    paths = generate_paths(_CONFIG, 100.0)
    np.testing.assert_allclose(paths.spot, np.round(paths.spot, 2))
    np.testing.assert_allclose(paths.demand, np.round(paths.demand, 1))


def test_demand_noise_stays_within_limits() -> None:
    demand = generate_paths(_CONFIG, 100.0).demand
    previous = np.column_stack([np.full(len(demand), 100.0), demand[:, :-1]])
    assert np.abs(demand - 1.028 * previous).max() <= 1.5 + 0.05 + 1e-9


def test_spot_distribution_matches_parameters() -> None:
    spot = generate_paths(SimulationConfig(scenario_count=20_000), 100.0).spot
    assert abs(spot.mean() - 100.0) < 0.5
    assert abs(spot.std() - 33.0) < 0.5

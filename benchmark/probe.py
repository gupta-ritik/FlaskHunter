"""Controlled synthetic inputs. Each invocation starts with fresh state."""

import random
import sys
from datetime import UTC, datetime
from unittest.mock import Mock


def exercise(case: int, probe: str) -> None:
    variant = case % 2
    state: list[int] = []
    if case == 0:
        if probe == "order_dependence":
            state.append(1)
        assert not state, "dirty fixture"
    elif case == 1:
        for _ in range(2 if probe == "shared_state" else 1):
            assert not state, "cache already populated"
            state.append(1)
    elif case < 4:
        ready_at = 250 if probe == "timing" else 0
        assert ready_at <= (10, 100)[variant], "deadline missed"
    elif case < 6:
        instant = datetime.fromtimestamp(
            1767312001 if probe == "clock_timezone" else 1767311999, UTC
        )
        assert (instant.day, instant.hour)[variant] == (1, 23)[variant], "rollover"
    elif case < 8:
        rng = random.Random(1 if probe == "randomness" else 2)
        assert rng.random() > (0.2, 0.5)[variant], "invalid sample"
    elif case < 10:
        client = Mock(return_value=200)
        if probe == "network":
            client.side_effect = (TimeoutError, ConnectionError)[variant]
        try:
            response = client()
        except (TimeoutError, ConnectionError) as exc:
            raise AssertionError("service unavailable") from exc
        assert response == 200
    else:
        assert sorted([case, 0]) == [0, case]


if __name__ == "__main__":
    try:
        exercise(int(sys.argv[1]), sys.argv[2])
    except AssertionError as error:
        print(str(error))
        sys.exit(1)

"""Bounded paired replay for the bundled order case."""

from collections.abc import Callable
from time import monotonic
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from flakehunter.sandbox import run_probe


class State(TypedDict):
    pairs: list[list[int]]
    cause: str
    elapsed_s: float


def investigate(run: Callable[[str], int] = run_probe) -> State:
    start = monotonic()

    def replay(state: State) -> State:
        trigger = run("trigger")
        control = run("control") if monotonic() - start < 540 else 124
        pairs = [*state["pairs"], [trigger, control]]
        cause = "order_dependence" if pairs == [[1, 0], [1, 0]] else "unknown"
        return State(pairs=pairs, cause=cause, elapsed_s=monotonic() - start)

    def route(state: State) -> str:
        if state["pairs"] == [[1, 0]] and state["elapsed_s"] < 500:
            return "replay"
        return END

    graph = StateGraph(State)
    graph.add_node("replay", replay)
    graph.add_edge(START, "replay")
    graph.add_conditional_edges("replay", route, ["replay", END])
    result = graph.compile().invoke(State(pairs=[], cause="unknown", elapsed_s=0))
    return State(
        pairs=result["pairs"], cause=result["cause"], elapsed_s=result["elapsed_s"]
    )

"""Adaptive rock-paper-scissors player for the freeCodeCamp challenge."""
from collections import deque

MOVES = "RPS"
BEATS = {"R": "P", "P": "S", "S": "R"}


def player(prev_play, state={}):
    # An empty previous move marks the start of a new match.
    if not prev_play:
        state.clear()
        state.update(opponent=[], ours=[], predictions={}, scores={})
    elif prev_play in MOVES:
        state["opponent"].append(prev_play)
        for name, prediction in state["predictions"].items():
            state["scores"].setdefault(name, deque(maxlen=100)).append(
                int(prediction == prev_play)
            )

    theirs = state["opponent"]
    ours = state["ours"]
    predictions = {}

    # Repeating sequences, including Quincy's five-move cycle.
    for period in (3, 5, 6, 10):
        if len(theirs) >= period:
            predictions[f"period_{period}"] = theirs[-period]

    if ours:
        # A bot that counters our last move, like Kris.
        predictions["last_move_counter"] = BEATS[ours[-1]]
        # A bot that counters the most common move in our last ten, like Mrugesh.
        recent = ours[-10:]
        most_common = max(set(recent), key=recent.count)
        predictions["frequency_counter"] = BEATS[most_common]

        # Estimate the most common move following our latest move, as Abbey does.
        history = ["R"] + ours
        context = ours[-1]
        counts = {move: 0 for move in MOVES}
        for previous, following in zip(history, history[1:]):
            if previous == context:
                counts[following] += 1
        predicted_ours = max(MOVES, key=lambda move: counts[move])
        predictions["transition_counter"] = BEATS[predicted_ours]

    if len(theirs) >= 2:
        # Also learn patterns in the opponent's own move sequence.
        for order in (1, 2, 3):
            if len(theirs) > order:
                context = theirs[-order:]
                counts = {move: 0 for move in MOVES}
                for i in range(len(theirs) - order):
                    if theirs[i:i + order] == context:
                        counts[theirs[i + order]] += 1
                if any(counts.values()):
                    predictions[f"opponent_order_{order}"] = max(
                        MOVES, key=lambda move: counts[move]
                    )

    if predictions:
        # Choose the expert whose recent predictions have been most accurate.
        def accuracy(name):
            scores = state["scores"].get(name, ())
            return sum(scores) / len(scores) if scores else 0

        best = max(predictions, key=accuracy)
        move = BEATS[predictions[best]]
    else:
        move = "R"
    state["predictions"] = predictions
    ours.append(move)
    return move

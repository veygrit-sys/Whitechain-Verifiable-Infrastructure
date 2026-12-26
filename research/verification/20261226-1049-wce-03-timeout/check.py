"""Compare terminal ledgers in a bounded model of timed-out requests."""
from functools import cache
from itertools import permutations, product
import json

RESULTS = ("ok", "retry", "conflict", "denied", "timeout")


def sequential(state, key, amount):
    remaining, a, b = state
    old = (a, b)[key]
    if old:
        return ("retry" if old == amount else "conflict"), state
    if remaining < amount:
        return "denied", state
    return "ok", (remaining - amount, (amount if key == 0 else a), (amount if key == 1 else b))


def expanded(history, budget):
    optional = [i for i, row in enumerate(history) if row[-1] == "timeout"]
    required = {i for i, row in enumerate(history) if row[-1] != "timeout"}
    outcomes = set()
    for choices in product((False, True), repeat=len(optional)):
        retained = required | {i for i, keep in zip(optional, choices) if keep}
        for order in permutations(retained):
            if any(history[j][1] < history[i][0]
                   for p, i in enumerate(order) for j in order[p + 1:]):
                continue
            state = (budget, 0, 0)
            for i in order:
                _, _, key, amount, view = history[i]
                verdict, state = sequential(state, key, amount)
                if view not in (verdict, "timeout"):
                    break
            else:
                outcomes.add(state)
    return outcomes


def state_search(history, budget):
    predecessors = tuple(sum(1 << i for i, h in enumerate(history) if h[1] < first)
                         for first, *_ in history)
    complete = (1 << len(history)) - 1

    @cache
    def visit(seen, remaining, spent):
        if seen == complete:
            return {(remaining, *spent)}
        out = set()
        for i, (_, _, key, amount, view) in enumerate(history):
            bit = 1 << i
            if bit & seen or predecessors[i] & ~seen:
                continue
            next_seen = seen | bit
            if view == "timeout":
                out |= visit(next_seen, remaining, spent)
            old = spent[key]
            if old:
                verdict = "retry" if old == amount else "conflict"
            else:
                verdict = "ok" if remaining >= amount else "denied"
            if view not in (verdict, "timeout"):
                continue
            if verdict == "ok":
                new = list(spent)
                new[key] = amount
                out |= visit(next_seen, remaining - amount, tuple(new))
            else:
                out |= visit(next_seen, remaining, spent)
        return out

    return visit(0, budget, (0, 0))


def main():
    cases = ambiguous = rejected = 0
    intervals = (((0, 1), (2, 3), (4, 5)), ((0, 4), (1, 2), (3, 5)),
                 ((0, 4), (0, 4), (1, 2)))
    for times in intervals:
        for keys, amounts, responses in product(product((0, 1), repeat=3),
                                                product((1, 2), repeat=3),
                                                product(RESULTS, repeat=3)):
            history = tuple((*t, k, a, v) for t, k, a, v in zip(times, keys, amounts, responses))
            got = state_search(history, 2)
            assert got == expanded(history, 2), history
            cases += 1
            ambiguous += len(got) > 1
            rejected += not got
    witness = ((0, 3, 0, 1, "timeout"), (1, 2, 1, 1, "ok"))
    assert state_search(witness, 2) == {(0, 1, 1), (1, 0, 1)}
    print(json.dumps({"histories": cases, "infeasible": rejected,
                      "ambiguous_terminal_ledger": ambiguous}))


if __name__ == "__main__":
    main()

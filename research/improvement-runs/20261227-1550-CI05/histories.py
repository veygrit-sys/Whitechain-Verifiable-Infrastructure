"""Offline exact check of bounded synthetic WCE-03/10 call/response histories."""
from dataclasses import dataclass
from functools import cache
from itertools import permutations
import json
from random import Random


@dataclass(frozen=True)
class Event:
    start: int
    end: int | None
    key: int
    amount: int
    result: str | None


def advance(balance, values, event):
    known = dict(values)
    if event.key in known:
        outcome = 'duplicate' if known[event.key] == event.amount else 'conflict'
    elif balance < event.amount:
        outcome = 'decline'
    else:
        known[event.key] = event.amount
        balance -= event.amount
        outcome = 'accept'
    return balance, tuple(sorted(known.items())), outcome


def check(events, final, ordered=True):
    ancestors = tuple(sum(1 << i for i, other in enumerate(events)
                          if ordered and other.end is not None and other.end < event.start)
                      for event in events)
    mandatory = sum(1 << i for i, event in enumerate(events) if event.result is not None)

    @cache
    def dfs(mask, balance, values):
        if mask & mandatory == mandatory and (balance, values) == final:
            return True
        for i, event in enumerate(events):
            flag = 1 << i
            if mask & flag or ancestors[i] & ~mask:
                continue
            b, v, outcome = advance(balance, values, event)
            if (event.result is None or event.result == outcome) and dfs(mask | flag, b, v):
                return True
        return False

    return dfs(0, 5, ())


def exhaustive(events, final):
    for n in range(len(events) + 1):
        for order in permutations(range(len(events)), n):
            included = set(order)
            if any(event.result is not None and i not in included for i,event in enumerate(events)):
                continue
            if any(events[later].end is not None and events[later].end < events[earlier].start
                   for i, earlier in enumerate(order) for later in order[i+1:]):
                continue
            storage = {}
            balance = 5
            for idx in order:
                event = events[idx]
                if event.key in storage:
                    reply = 'duplicate' if storage[event.key] == event.amount else 'conflict'
                elif event.amount <= balance:
                    reply = 'accept'
                    storage[event.key] = event.amount
                    balance -= event.amount
                else:
                    reply = 'decline'
                if event.result is not None and reply != event.result:
                    break
            else:
                if (balance,tuple(sorted(storage.items()))) == final:
                    return True
    return False


def main():
    rng = Random(20261227)
    labels = ('accept','duplicate','conflict','decline')
    late_accept = (Event(0,1,0,2,'duplicate'), Event(2,3,0,2,'accept'))
    assert check(late_accept, (3,((0,2),)), ordered=False)
    assert not check(late_accept, (3,((0,2),)))
    positives = ignored_order = 0
    for _ in range(8000):
        events = []
        balance, values = 5, ()
        for step in range(rng.randrange(1,7)):
            event = Event(step*2, step*2+rng.randrange(1,7), rng.randrange(3), rng.randrange(1,5), None)
            b, v, reply = advance(balance, values, event)
            if rng.random() < 0.18:
                events.append(Event(event.start, None, event.key, event.amount, None))
                if rng.getrandbits(1):
                    balance, values = b,v
            else:
                balance, values = b,v
                if rng.random() < 0.22:
                    reply = rng.choice(labels)
                events.append(Event(event.start, event.end, event.key, event.amount, reply))
        final = (balance,values)
        expected = exhaustive(tuple(events), final)
        assert check(tuple(events),final) == expected
        positives += expected
        ignored_order += not expected and check(tuple(events),final,ordered=False)
    print(json.dumps(dict(histories=8000, matched=8000, linearizable=positives, extra_if_order_ignored=ignored_order)))


if __name__ == '__main__':
    main()

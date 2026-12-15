"""Is each elicited LLM strategy a Nash equilibrium of the repeated prisoner's dilemma against itself?

Every strategy here looks back at most three rounds, with its own rules for rounds 1-3 (memory-2 and memory-3
players were asked separately about round 2 and round 3). Against such a fixed opponent, the best possible reply is a
Markov decision problem whose state is the last min(t, 3) outcomes: 1 + 4 + 16 + 64 = 85 states. Solving it exactly
(policy iteration, one 85 x 85 linear solve per step) gives the most anyone can earn against the strategy. The
strategy is a symmetric Nash equilibrium when that is no more than it earns against a copy of itself; the
difference is its exploitability ("gain from deviating").

Conventions
- Payoffs (R, S, T, P) = (3, 0, 5, 1), outcomes written (own move, other's move), as in the strategy CSVs.
- The game continues after each round with probability delta (Pal et al.'s stopping probability w = 1 - delta).
  Payoffs are per round: (1 - delta) * sum_t delta^t u_t, which equals E[total] / E[length]. delta = 0.99 is
  Pal et al.'s w = 0.01; an expected length of 63 rounds (the tournament's shortest) is delta = 62/63.
- Noise eps: each player's intended move is flipped with probability eps, and both see the move as played (axelrod's
  noise). The deviator is subject to the same noise.
- fixed_horizon(): the deviator knows the game lasts exactly T rounds (the strategy does not use T), solved by
  backward induction. This is the most a player could squeeze out of the strategy in the tournament's 63-round games.
"""
from functools import lru_cache
from itertools import product

import numpy as np

OUT = ["CC", "CD", "DC", "DD"]                        # (own, other)
PAY = np.array([3.0, 0.0, 5.0, 1.0])                  # row player's payoff for each outcome
SWAP = [0, 2, 1, 3]                                   # outcome index seen from the other side
STATES = [()] + [s for k in (1, 2, 3) for s in product(range(4), repeat=k)]
INDEX = {s: i for i, s in enumerate(STATES)}
NXT = np.array([[INDEX[(s + (o,))[-3:]] for o in range(4)] for s in STATES])        # (85, 4)


class Strategy:
    """p(h) = probability of cooperating after history h (tuple of outcome indices, own move first, oldest first;
    only the last three rounds are ever passed)."""

    def __init__(self, name, p0, r2=None, r3=None, later=None, memory=1, group="", note=""):
        self.name, self.memory, self.group, self.note = name, memory, group, note
        self.p0, self.r2, self.r3, self.later = p0, r2, r3, later

    def p(self, h):
        t = len(h)
        if t == 0:
            return self.p0
        if self.memory == 1:
            return self.later[h[-1:]]
        if self.memory == 2:
            return self.r2[h[-1:]] if t == 1 else self.later[h[-2:]]
        return self.r2[h] if t == 1 else self.r3[h] if t == 2 else self.later[h[-3:]]

    def vector(self):
        """p_C in every one of the 85 states, from this strategy's own point of view."""
        return np.array([self.p(s) for s in STATES])

    def vector_as_opponent(self):
        """p_C of this strategy in each state written from the OTHER player's point of view."""
        return np.array([self.p(tuple(SWAP[o] for o in s)) for s in STATES])


def memory_one(name, p0, cc, cd, dc, dd, **kw):
    table = {(0,): cc, (1,): cd, (2,): dc, (3,): dd}
    return Strategy(name, p0, later=table, memory=1, **kw)


def _flip(x, eps):
    return x * (1 - eps) + (1 - x) * eps


def outcome_probs(a_mine, q_other, eps):
    """(n, 4) outcome probabilities given my chance a_mine and the other's chance q_other of intending C."""
    a, q = _flip(a_mine, eps), _flip(q_other, eps)
    return np.stack([a * q, a * (1 - q), (1 - a) * q, (1 - a) * (1 - q)], axis=-1)


def _evaluate(a, q, delta, eps):
    """Per-round discounted payoff of the row player in every state, both sides playing fixed state->p_C maps."""
    P = outcome_probs(a, q, eps)                                       # (85, 4)
    n = len(STATES)
    M = np.zeros((n, n))
    np.add.at(M, (np.repeat(np.arange(n), 4), NXT.ravel()), P.ravel())
    r = (1 - delta) * P @ PAY
    return np.linalg.solve(np.eye(n) - delta * M, r), P, M


def _occupancy(M, delta):
    """Discounted state occupancy from the start state, normalised to sum to 1."""
    n = len(STATES)
    e0 = np.zeros(n); e0[0] = 1
    return (1 - delta) * np.linalg.solve((np.eye(n) - delta * M).T, e0)


def self_play(s, delta, eps=0.0):
    """Payoff per round of s against a copy of itself, and its cooperation rate (discounted)."""
    a, q = s.vector(), s.vector_as_opponent()
    V, P, M = _evaluate(a, q, delta, eps)
    occ = _occupancy(M, delta)
    return V[0], float(occ @ (P[:, 0] + P[:, 1]))


def play(dev_vector, s, delta, eps=0.0):
    """Row player using the state->p_C map dev_vector against s: (row payoff, s's payoff, row coop rate)."""
    q = s.vector_as_opponent()
    V, P, M = _evaluate(dev_vector, q, delta, eps)
    occ = _occupancy(M, delta)
    other = occ @ (P @ PAY[SWAP])
    return V[0], float(other), float(occ @ (P[:, 0] + P[:, 1]))


def best_response(s, delta, eps=0.0, max_iter=200):
    """Exact best reply to s by policy iteration. Returns (value per round, deterministic policy as 0/1 vector)."""
    q = s.vector_as_opponent()
    pol = np.zeros(len(STATES))                                         # start from Always Defect
    for _ in range(max_iter):
        V, _, _ = _evaluate(pol, q, delta, eps)
        Q = []
        for a in (0.0, 1.0):
            P = outcome_probs(np.full(len(STATES), a), q, eps)
            Q.append((1 - delta) * P @ PAY + delta * (P * V[NXT]).sum(1))
        Q = np.array(Q)                                                  # (2, 85)
        new = np.where(Q[1] > Q[0] + 1e-12, 1.0, np.where(Q[0] > Q[1] + 1e-12, 0.0, pol))
        if np.array_equal(new, pol):
            return V[0], pol
        pol = new
    raise RuntimeError("policy iteration did not converge")


def fixed_horizon(s, T, eps=0.0):
    """Best reply when the deviator knows the game lasts exactly T rounds, and s's own per-round payoff in self-play
    over the same T rounds. Both per round (total / T)."""
    q = s.vector_as_opponent()
    a = s.vector()
    Vb = np.zeros(len(STATES)); Vs = np.zeros(len(STATES))
    Pc = outcome_probs(np.ones(len(STATES)), q, eps); Pd = outcome_probs(np.zeros(len(STATES)), q, eps)
    Ps = outcome_probs(a, q, eps)
    for _ in range(T):
        Vb = np.maximum(Pc @ PAY + (Pc * Vb[NXT]).sum(1), Pd @ PAY + (Pd * Vb[NXT]).sum(1))
        Vs = Ps @ PAY + (Ps * Vs[NXT]).sum(1)
    return Vb[0] / T, Vs[0] / T


def describe_policy(pol, s, delta, eps):
    """Plain-words summary of what the best reply does on the path of play against s."""
    q = s.vector_as_opponent()
    _, _, M = _evaluate(pol, q, delta, eps)
    occ = _occupancy(M, delta)
    intended = float(occ @ pol)
    _, _, coop = play(pol, s, delta, eps)
    if intended < 0.02:
        return "always defect", coop
    if intended > 0.98:
        return "always cooperate", coop
    return f"mixed (cooperates {intended:.0%})", coop

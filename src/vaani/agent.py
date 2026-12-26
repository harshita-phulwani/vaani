"""The dialogue manager. One Agent per call."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import text as tx
from .lexicon import CATEGORIES, INTENTS, NAMES, NO, REPLIES, YES
from .store import Store, eligible

SLOTS = {"complaint": ("category", "area"), "status": ("ticket",), "scheme": ("age", "income")}
LIMITS = {"area": (1, 300), "ticket": (1000, 999_999), "age": (1, 120), "income": (0, 100_000_000)}
MAX_CONFUSION = 2


@dataclass
class Reply:
    text: str
    language: str
    key: str
    done: bool = False                     # the current task is finished
    handoff: dict[str, Any] | None = None  # summary for the person who takes over


@dataclass
class Agent:
    store: Store
    fuzzy: bool = True
    language: str = "en"
    task: str | None = None
    slots: dict[str, Any] = field(default_factory=dict)
    confirming: bool = False
    confusion: int = 0
    history: list[tuple[str, str]] = field(default_factory=list)
    last: tuple[str, dict] = ("welcome", {})

    def greet(self) -> Reply:
        return self._say("welcome")

    def turn(self, said: str, heard: float = 1.0) -> Reply:
        """Handle one caller turn.

        ``heard`` is the share of the last reply that played before the caller
        spoke. A "yes" to a question the caller cut off is not consent.
        """
        self.history.append(("caller", said))
        tokens = tx.words(said)
        if not tokens:
            return self._confused()
        self.language = tx.detect(said, self.language)
        has = lambda phrases: any(tx.contains(tokens, p, self.fuzzy) for p in phrases)
        intents = [name for name, phrases in INTENTS.items() if has(phrases)]

        if "emergency" in intents:
            return self._handoff("emergency", "emergency")
        if "human" in intents:
            return self._handoff("handoff", "the caller asked for a person")
        if "repeat" in intents:
            return self._say(self.last[0], **self.last[1])
        if "cancel" in intents:
            self._reset()
            return self._say("cancelled", done=True)

        yes, no = has(YES), has(NO)
        wanted = next((i for i in ("status", "scheme", "complaint") if i in intents), None)
        category = next((c for c, phrases in CATEGORIES.items() if has(phrases)), None)
        if wanted is None and category and self.task is None:
            wanted = "complaint"  # "no water in ward 12" is a complaint
        if wanted and wanted != self.task and not (self.task and wanted == "complaint" and self.confirming):
            self._reset()
            self.task = wanted
        if self.task is None:
            return self._confused()

        filled = self._fill(said, category)
        if self.confirming:
            if filled:
                return self._next()  # a correction: "no, ward 14"
            if yes and not no:
                return self._next() if heard < 0.9 else self._commit()
            if no and not yes:
                self.slots, self.confirming = {}, False
                return self._next()
            return self._confused()
        if not filled and not wanted:
            return self._confused()
        self.confusion = 0
        return self._next()

    def _fill(self, said: str, category: str | None) -> bool:
        before = dict(self.slots)
        if self.task == "complaint" and category:
            self.slots["category"] = category
        values = [int(v) for v in tx.numbers(said)]
        order = [s for s in SLOTS[self.task] if s in LIMITS]
        missing = [s for s in order if s not in self.slots] or order[-1:]
        for value in values:
            slot = next((s for s in missing if LIMITS[s][0] <= value <= LIMITS[s][1]), None)
            if slot:
                self.slots[slot] = value
                missing.remove(slot)
        return self.slots != before

    def _next(self) -> Reply:
        self.confusion = 0
        for slot in SLOTS[self.task]:
            if slot not in self.slots:
                return self._say("ask_" + slot)
        if self.task == "complaint":
            self.confirming = True
            return self._say("confirm", **self.slots)
        if self.task == "status":
            ticket = self.slots["ticket"]
            row = self.store.get(ticket)
            if row is None:
                self.slots.clear()
                return self._say("no_ticket", ticket=ticket)
            self._reset()
            return self._say("status", done=True, ticket=ticket, category=row[0], area=row[1], state=row[2])
        ok = eligible(self.slots["age"], self.slots["income"])
        self._reset()
        return self._say("eligible" if ok else "not_eligible", done=True)

    def _commit(self) -> Reply:
        ticket = self.store.add(self.slots["category"], self.slots["area"])
        self._reset()
        return self._say("registered", done=True, ticket=ticket)

    def _confused(self) -> Reply:
        self.confusion += 1
        if self.confusion > MAX_CONFUSION:
            return self._handoff("handoff", "the agent did not understand three times in a row")
        key, values = self.last
        question = key if key.startswith(("ask_", "confirm")) else "welcome"
        reply = self._say(question, **(values if question == key else {}))
        reply.text = f"{REPLIES['sorry'][self.language]} {reply.text}"
        return reply

    def _handoff(self, key: str, reason: str) -> Reply:
        summary = {"reason": reason, "language": self.language, "task": self.task, "known": dict(self.slots),
                   "last_turns": self.history[-6:]}
        self._reset()
        reply = self._say(key, done=True)
        reply.handoff = summary
        return reply

    def _reset(self) -> None:
        self.task, self.slots, self.confirming, self.confusion = None, {}, False, 0

    def _say(self, key: str, done: bool = False, **values: Any) -> Reply:
        self.last = (key, values)
        shown = {k: NAMES[v][self.language] if v in NAMES else v for k, v in values.items()}
        text = REPLIES[key][self.language].format(**shown)
        self.history.append(("agent", text))
        return Reply(text, self.language, key, done)

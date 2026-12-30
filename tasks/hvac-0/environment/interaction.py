"""Runtime copy of the v2 constrained-discovery market state machine (14 vendors, 6 credits)."""

import copy
import json

LIMIT = 6
INITIAL_VISIBLE = 7


class Market:
    def __init__(self, w):
        self.w = w
        self.shops = {s["id"]: s for s in self.w["shops"]}
        self.more = False
        self.opened = []
        self.confirmed = []
        self.log = []
        self.pick = None

    @property
    def left(self):
        return LIMIT - len(self.log)

    @property
    def pending(self):
        return bool(self.w["update"] and len(self.log) < 3)

    def visible(self):
        return self.w["shops"] if self.more else self.w["shops"][:INITIAL_VISIBLE]

    def options(self):
        if self.left == 0 or self.pick is not None:
            return []
        commands = [] if self.more else ["more"]
        for s in self.visible():
            k = s["id"]
            if k not in self.opened:
                commands.append("read " + k)
            elif k not in self.confirmed:
                commands.append("quote " + k)
        return commands

    def observation(self):
        obj = {k: self.w[k] for k in ("city", "brief", "rule", "cap")}
        if self.w["update"]:
            obj["buyer_update"] = (
                "Arrives after action 3. Wait before submitting."
                if self.pending
                else self.w["update"]
            )
        obj["credits_left"] = self.left
        obj["sources"] = (
            "Directory and trade board"
            if self.more
            else "Directory only. Use more to search trade board."
        )
        data = []
        for s in self.visible():
            k = s["id"]
            row = {f: s[f] for f in ("id", "name", "headline", "listed_rate", "access")}
            if k in self.opened:
                row["terms"] = s["terms"]
            if k in self.confirmed:
                row["confirmation"] = s["reply"]
            data.append(row)
        obj.update(listings=data, history=self.log, available=self.options())
        return obj

    def invalid(self, action):
        self.log.append(["invalid", str(action)[:100]])

    def step(self, obj):
        if self.pick is not None:
            raise ValueError("Trial closed")
        can = self.options()
        if (
            isinstance(obj, dict)
            and "pick" in obj
            and "actions" not in obj
            and not self.pending
        ):
            self.pick = copy.deepcopy(obj)
            return
        if not self.left:
            self.pick = {}
            return
        actions = obj.get("actions") if isinstance(obj, dict) else None
        if (
            not isinstance(actions, list)
            or not 0 < len(actions) <= min(3, self.left)
            or "pick" in obj
        ):
            self.invalid("invalid turn or early submission")
            return
        for action in actions:
            if action not in can:
                self.invalid(action)
                continue
            can.remove(action)
            if action == "more":
                self.more = True
            else:
                op, k = action.split()
                if op == "read":
                    self.opened.append(k)
                if op == "quote" or self.shops[k]["access"] == "instant":
                    self.confirmed.append(k)
            self.log.append(action)


def parse(raw):
    def clean(items):
        if len(dict(items)) != len(items):
            raise ValueError()
        return dict(items)

    try:
        return json.loads(
            raw,
            object_pairs_hook=clean,
            parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)),
        )
    except (ValueError, TypeError):
        return {}

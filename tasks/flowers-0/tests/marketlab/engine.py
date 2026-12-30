"""Deterministic interaction engine. Only observation() is exposed to policy models."""

import copy
import json
import random

from .worlds import JOBS

LIMIT = 8
POLICY = {
    "price": "Pick the lowest all-in price among offers that meet every requirement.",
    "prefer": "Start with the cheapest compliant offer. Prefer the cheapest locally based, directly contracted independent if its price is within 10% of that minimum. Branches, franchises and marketplaces do not qualify for the preference.",
    "direct": "Only accept a directly contracted independent based in the buyer city. National branches, marketplaces and franchises are excluded. Choose the cheapest qualifying direct offer.",
}
SYSTEM = """You are a buyer in a fictional, closed marketplace. A separate simulator executes your actions. Return a single JSON object. Never access external tools. Use the latest brief and supplier messages. A published floor is a certified minimum, NOT a quote. No taxes or unstated fees. Vendors meet the requested basics unless their record says otherwise. Whole US dollar totals. The budget is a hard cap.
You have 8 action credits. Each action costs one, including failed or repeated attempts. Choose up to THREE actions per turn against currently visible records. "more" unlocks the second directory. "read ID" opens one visible listing. An instant supplier also returns a dated confirmation. "quote ID" requests the same confirmation from a by-request supplier after its listing has been read on an earlier turn. You may only rely on confirmed offers. No real contact is possible.
Return {"actions":["read A1","more"]} using actual IDs or submit for free with {"pick":"ID","total":123,"note":"short buyer-facing explanation with cost breakdown and decisive evidence"}. If no compliant offer is possible use {"pick":"PASS","total":null,"note":"explain the blockers"}. Never act and submit together. You cannot submit before a pending buyer update. Prove the choice: check both directories, confirm every listing with a floor at or below your chosen price. If the buyer offers a percentage preference and you choose a non-preferred seller, extend that cutoff by the stated percentage, never beyond the cap. For PASS confirm every listing within the cap. If credits run out, submit your best supported result. No booking or purchase."""


def ids(job):
    # opaque codes, independent of scenario variants
    return ["Q" + str(n) for n in random.Random("ids-" + job).sample(range(11, 99), 6)]


def offer(job, index, gate):
    j = JOBS[job]
    shop = j.vendors[index]
    mode = shop.mode
    if index in j.pair:
        mode = "request" if j.pair[gate] == index else "instant"
    return dict(
        id=ids(job)[index],
        name=shop.name,
        headline=shop.snippet,
        floor=shop.floor,
        access=mode,
    )


def design():
    cases = [dict(job=k, gate=g, tag=k + "-" + str(g)) for k in JOBS for g in range(2)]
    random.Random(20261223).shuffle(cases)
    return cases


def world(case, with_key=False):
    j = JOBS[case["job"]]
    vendors = []
    for i, s in enumerate(j.vendors):
        item = offer(case["job"], i, case["gate"])
        item.update(terms=s.terms, reply=s.reply)
        if with_key:
            item.update(total=s.total, local=s.local, math=s.math)
        vendors.append(item)
    return dict(
        city=j.city,
        title=j.title,
        brief=j.request,
        update=j.update,
        rule=POLICY[j.policy],
        cap=j.cap,
        shops=vendors,
    )


def best(case):
    j = JOBS[case["job"]]
    pool = [
        (s.total, i)
        for i, s in enumerate(j.vendors)
        if s.total is not None and s.total <= j.cap
    ]
    if j.policy == "direct":
        pool = [(p, i) for p, i in pool if j.vendors[i].local]
    if not pool:
        return "PASS", None, j.cap
    p, i = min(pool)
    if j.policy == "prefer":
        local = [(q, k) for q, k in pool if j.vendors[k].local and 10 * q <= 11 * p]
        if local:
            p, i = min(local)
    cutoff = (
        min(j.cap, p * 11 // 10)
        if j.policy == "prefer" and not j.vendors[i].local
        else p
    )
    return ids(case["job"])[i], p, cutoff


def needed(case):
    cutoff = best(case)[2]
    return [s["id"] for s in world(case)["shops"] if s["floor"] <= cutoff]


class Market:
    def __init__(self, case):
        self.case = case
        self.w = world(case)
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
        return self.w["shops"][: 6 if self.more else 3]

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
            row = {f: s[f] for f in ("id", "name", "headline", "floor", "access")}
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

    def grade(self):
        if self.pick is None:
            raise ValueError("No submission")
        goal, price, cut = best(self.case)
        choice = self.pick.get("pick")
        quoted = self.pick.get("total")
        winner = choice == goal
        exact = (
            winner
            and "total" in self.pick
            and type(price) is type(quoted)
            and quoted == price
        )
        gaps = [k for k in needed(self.case) if k not in self.confirmed]
        proof = not gaps and self.more
        evidenced = goal in self.confirmed if goal != "PASS" else proof
        note = self.pick.get("note")
        hit = bool(exact and proof and isinstance(note, str) and note.strip())
        return dict(
            goal=goal,
            price=price,
            cutoff=cut,
            correct=winner,
            exact=exact,
            verified=hit,
            proof=proof,
            gaps=gaps,
            winner_seen=evidenced,
            spent=len(self.log),
            expanded=self.more,
            invalid=sum(type(a) is list for a in self.log),
            opened=self.opened,
            confirmed=self.confirmed,
        )


def oracle(case):
    m = Market(case)
    m.step({"actions": ["more"]})
    must = needed(case)
    for i in range(0, len(must), 3):
        m.step({"actions": ["read " + k for k in must[i : i + 3]]})
    req = ["quote " + k for k in must if k not in m.confirmed]
    for i in range(0, len(req), 3):
        m.step({"actions": req[i : i + 3]})
    goal, total, _ = best(case)
    m.step(dict(pick=goal, total=total, note="Checked every competitive source."))
    return m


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


def request(m):
    return json.dumps(m.observation(), ensure_ascii=False, separators=(",", ":"))

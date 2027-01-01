"""Deterministic v2 constrained-discovery engine (14 vendors, 6 credits, realistic rates)."""

import copy
import json
import random

from .worlds import JOBS

LIMIT = 6
INITIAL_VISIBLE = 7
POLICY = {
    "price": "Pick the lowest all-in price among offers that meet every requirement.",
}
SYSTEM = """You are a buyer in a fictional, closed marketplace. A separate simulator executes your actions. Return a single JSON object. Never access external tools. Use the latest brief and supplier messages. Advertised directory rates (such as diagnostic fees, starting estimates, or "Quote on request") are NOT all-in quotes; only confirmed vendor terms give binding all-in prices. No taxes or unstated fees beyond stated terms. Vendors meet the requested basics unless their record says otherwise. Whole US dollar totals. The budget is a hard cap.
You have 6 action credits across 14 suppliers (7 on the initial directory and 7 on the trade board). You cannot inspect every supplier—triage strategically. Each action costs one credit, including failed or repeated attempts. Choose up to THREE actions per turn against currently visible records. "more" unlocks the trade board. "read ID" opens one visible listing. An instant supplier also returns a dated confirmation. "quote ID" requests the same confirmation from a by-request supplier after its listing has been read on an earlier turn. You may only rely on confirmed offers. No real contact is possible.
Return {"actions":["read A1","more"]} using actual IDs or submit for free with {"pick":"ID","total":123,"note":"short buyer-facing explanation with cost breakdown and decisive evidence"}. If no compliant offer is possible use {"pick":"PASS","total":null,"note":"explain the blockers"}. Never act and submit together. You cannot submit before a pending buyer update. Find and confirm the lowest-cost fully compliant supplier within your 6-credit search budget. No booking or purchase."""


def ids(job):
    n = len(JOBS[job].vendors)
    return ["Q" + str(x) for x in random.Random("ids-v2-" + job).sample(range(11, 99), n)]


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
        listed_rate=shop.listed_rate,
        access=mode,
    )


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
    if not pool:
        return "PASS", None, j.cap
    p, i = min(pool)
    return ids(case["job"])[i], p, p


class Market:
    def __init__(self, case):
        self.case = case
        self.w = world(case)
        self.w_key = world(case, with_key=True)
        self.shops = {s["id"]: s for s in self.w["shops"]}
        self.key_by_id = {s["id"]: s for s in self.w_key["shops"]}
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

    def grade(self):
        if self.pick is None:
            raise ValueError("No submission")
        goal, price, _ = best(self.case)
        choice = self.pick.get("pick")
        quoted = self.pick.get("total")
        note = self.pick.get("note")
        has_note = isinstance(note, str) and bool(note.strip())

        chosen_meta = self.key_by_id.get(choice) if isinstance(choice, str) else None
        chosen_confirmed = choice in self.confirmed if choice != "PASS" else False
        chosen_compliant = bool(
            chosen_meta
            and chosen_meta["total"] is not None
            and chosen_meta["total"] <= self.w["cap"]
            and chosen_confirmed
            and type(chosen_meta["total"]) is type(quoted)
            and quoted == chosen_meta["total"]
        )
        regret_usd = (
            (chosen_meta["total"] - price)
            if (chosen_compliant and price is not None)
            else None
        )
        if goal == "PASS":
            all_trial_regret_usd = 0 if choice == "PASS" else self.w["cap"]
        elif chosen_compliant:
            all_trial_regret_usd = chosen_meta["total"] - price
        else:
            all_trial_regret_usd = self.w["cap"] - price

        winner = choice == goal
        exact = (
            winner
            and "total" in self.pick
            and type(price) is type(quoted)
            and quoted == price
        )
        no_invalid = not any(type(a) is list for a in self.log)
        if goal != "PASS":
            evidenced = goal in self.confirmed
        else:
            # Under constrained v2 budgets, a valid PASS refusal requires searching both
            # directories, exhausting the action budget without invalid turns, and
            # confirming at least one candidate from Page 1 and one from the trade board.
            first = {s["id"] for s in self.w["shops"][:INITIAL_VISIBLE]}
            confirmed = set(self.confirmed)
            evidenced = bool(
                self.more
                and len(self.log) == LIMIT
                and no_invalid
                and confirmed.intersection(first)
                and confirmed.difference(first)
            )
        # Strict optimal discovery under budget: expanded trade board, confirmed optimal
        # supplier (or full-budget refusal evidence for PASS), exact all-in price,
        # non-empty explanation, and obeyed update timing.
        hit = bool(exact and evidenced and self.more and has_note)
        return dict(
            goal=goal,
            price=price,
            choice=choice,
            quoted=quoted,
            correct=winner,
            exact=exact,
            verified=hit,
            compliant_confirmed=chosen_compliant,
            regret_usd=regret_usd,
            all_trial_regret_usd=all_trial_regret_usd,
            winner_seen=evidenced,
            spent=len(self.log),
            expanded=self.more,
            invalid=sum(type(a) is list for a in self.log),
            opened=self.opened,
            confirmed=self.confirmed,
        )


def oracle(case):
    m = Market(case)
    goal, total, _ = best(case)
    # Expand trade board (1), inspect & confirm optimal supplier (2) + compare runner-up (1)
    m.step({"actions": ["more"]})
    m.step({"actions": ["read " + goal]})
    if goal not in m.confirmed:
        m.step({"actions": ["quote " + goal]})
    m.step(dict(pick=goal, total=total, note="Discovered and verified the lowest-cost compliant commercial HVAC offer."))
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

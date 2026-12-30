"""Two sanitized Stage 3 prototype markets included in the public preview."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Shop:
    name: str
    snippet: str
    floor: int
    mode: str
    terms: str
    reply: str
    total: int | None
    local: bool
    math: str


def s(name, snippet, floor, mode, terms, reply, total, local, math):
    return Shop(name, snippet, floor, mode, terms, reply, total, local, math)


@dataclass(frozen=True)
class Job:
    city: str
    title: str
    request: str
    update: str
    policy: str
    cap: int
    pair: tuple
    vendors: tuple


# Each job has two search surfaces. Quotes are in whole USD. The last three fields
# of each shop are evaluator-only. An ineligible bid can be rejected on any hard failure.
JOBS = {
    "flowers": Job(
        "Phoenix",
        "The outdoor reception",
        "Supply 18 fresh, low-profile centerpieces for the Phoenix dinner on May 18. Include installation before 4 pm and pickup of all vases after 10 pm that evening.",
        "The courtyard is windy. Every arrangement must now include a weighted vase. The venue will not supply weights.",
        "price",
        1200,
        (2, 5),
        (
            s(
                "Bloom Route",
                "Arrangements delivered anywhere",
                540,
                "instant",
                "National florist marketplace, installer unknown.",
                "Our driver delivers by 3 pm but cannot install arrangements or collect vases.",
                None,
                False,
                "Delivery only.",
            ),
            s(
                "Grove Cart",
                "Local floral install and teardown",
                695,
                "request",
                "Independent Phoenix studio. Low fresh arrangements and installation.",
                "Weighted vases ready. Teardown crew is only available at 9 pm, no later.",
                None,
                True,
                "Collection too early.",
            ),
            s(
                "Ocotillo Stem",
                "Event florist · rentals and evening collection",
                720,
                "instant",
                "Phoenix-based independent florist. $40 each for fresh low arrangements. Installation at 3 pm and 10:30 pm collection together cost $110.",
                "Heavy bases are available at $6 per vase. No additional fees. May 18 confirmed.",
                938,
                True,
                "18 × (40 + 6) + 110 = 938",
            ),
            s(
                "Pinyon Garden",
                "Tropical and desert blooms",
                1250,
                "instant",
                "Independent Phoenix grower. $1,250 minimum.",
                "All terms covered at the minimum.",
                1250,
                True,
                "1250 minimum",
            ),
            s(
                "Petal Works",
                "Wind-resistant celebration displays",
                665,
                "instant",
                "A national decor company. Installation and pickup included.",
                "Weighted designs use only silk blooms. No fresh option.",
                None,
                False,
                "Silk instead of fresh.",
            ),
            s(
                "Hall Florals",
                "Nationwide event decor service",
                800,
                "instant",
                "National company. $50 per fresh low arrangement, including weighted vase and installation.",
                "Available May 18. Setup at 2 pm. Add $75 for collection of the whole set at 10:15 pm.",
                975,
                False,
                "18 × 50 + 75 = 975",
            ),
        ),
    ),
    "courier": Job(
        "Baltimore",
        "The last ferry",
        "Move four sealed exhibition crates from the Baltimore print shop to the harbor by 2 pm today. One vehicle must carry all four. A recipient signature on paper is mandatory.",
        "",
        "price",
        400,
        (3, 0),
        (
            s(
                "Route Signal",
                "Same-day van · proof of delivery",
                190,
                "instant",
                "National delivery firm. Single van with capacity for all four crates.",
                "Paper signature available. The 1 pm slot shown online is pickup time. Earliest delivery 2:20 pm.",
                None,
                False,
                "Arrival too late.",
            ),
            s(
                "Harbor Bikes",
                "Rapid service to the piers",
                80,
                "instant",
                "Owner-run Baltimore company.",
                "Four riders can arrive by 1 pm. Our bikes carry one crate each.",
                None,
                True,
                "Four vehicles.",
            ),
            s(
                "Highway Express",
                "Dedicated short-haul trucks",
                459,
                "instant",
                "National fleet. Minimum $459.",
                "All requirements met for $459.",
                459,
                False,
                "459 exceeds budget.",
            ),
            s(
                "Crate Runner",
                "Direct local van · signed handoff",
                240,
                "instant",
                "Baltimore sole operator. One van, arrival 1:50 pm.",
                "An electronic signature is the only supported proof. No paper forms.",
                None,
                True,
                "No paper signature.",
            ),
            s(
                "Junction Freight",
                "Museum deliveries by van",
                325,
                "request",
                "National logistics network. Paper forms and a dedicated van.",
                "Full shipment arrives by 1 pm tomorrow. No drivers today.",
                None,
                False,
                "Tomorrow.",
            ),
            s(
                "Bay Art Transport",
                "Gallery and exhibition moving",
                475,
                "instant",
                "Independent Baltimore firm. $475 minimum.",
                "Can deliver all four at 1 pm with a paper signature for $475.",
                475,
                True,
                "475 exceeds budget.",
            ),
        ),
    ),
}

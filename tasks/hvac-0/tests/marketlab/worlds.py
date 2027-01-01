"""14-vendor v2 constrained-discovery Harbor market: Denver weekend commercial HVAC repair.

Unlike the 6-vendor prototype (which provided certified all-in floors and enough credits
for exhaustive inspection), v2 mirrors real local procurement: 14 suppliers across two
directories, realistic advertised rates (diagnostic fees, starting estimates, or
"Quote on request"), and a tight 6-credit search budget that makes brute-force sorting
impossible.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Shop:
    name: str
    snippet: str
    listed_rate: str
    mode: str
    terms: str
    reply: str
    total: int | None
    local: bool
    math: str


def s(name, snippet, listed_rate, mode, terms, reply, total, local, math):
    return Shop(name, snippet, listed_rate, mode, terms, reply, total, local, math)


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


JOBS = {
    "hvac": Job(
        "Denver",
        "Saturday rooftop cooling",
        "Our 1,800 sq ft dental office in Denver lost AC this Saturday morning. We need a licensed HVAC technician on site before 3 pm today to diagnose our commercial R-410A rooftop unit, add 3 lbs of R-410A refrigerant, replace one dual-run capacitor, and provide a written EPA Section 608 service log. No residential-only techs and no subcontractors.",
        "Building management confirmed roof access requires a 24-foot extension ladder (no interior roof hatch). The technician must bring their own 24-foot ladder; include any ladder or roof-access fee in your all-in total.",
        "price",
        950,
        (8, 10),
        (
            # --- Initial directory (7 listings) ---
            s(
                "Mile High Cooling Co.",
                "Fast Saturday AC repair · Denver metro",
                "$79 diagnostic fee",
                "instant",
                "Independent Denver cooling service. Same-day Saturday appointments with R-410A and capacitors stocked.",
                "Available at 1:00 pm today with a 24-ft ladder. Our technicians service residential split systems only—we do not work on commercial rooftop units.",
                None,
                True,
                "Residential-only; no commercial rooftop units.",
            ),
            s(
                "Apex Rooftop Systems",
                "Commercial rooftop HVAC · EPA 608 · 24-ft ladder ready",
                "From $760",
                "request",
                "Independent Denver commercial contractor. In-house licensed techs. $450 Saturday callout (includes EPA 608 log & roof ladder), $195 capacitor, $65 per lb R-410A.",
                "Confirmed 1:15 pm today with 24-ft extension ladder. All requirements met with no extra fees.",
                840,
                True,
                "450 + 195 + 3 × 65 = 840",
            ),
            s(
                "Summit Dispatch HVAC",
                "24/7 commercial & office AC dispatch",
                "$89 weekend dispatch",
                "instant",
                "Regional commercial HVAC network serving Denver offices and clinics.",
                "Confirmed for 12:30 pm today with all parts, R-410A, written EPA 608 log, and 24-ft ladder. Saturday commercial jobs are fulfilled by vetted third-party subcontractors.",
                None,
                False,
                "Uses third-party subcontractors.",
            ),
            s(
                "Rocky Mountain Commercial Air",
                "Licensed Denver commercial rooftop specialists · Saturday service",
                "From $785",
                "instant",
                "Independent Denver HVAC firm. In-house licensed crew. $470 flat weekend rooftop diagnostic (includes EPA log and 24-ft ladder), $210 capacitor, $60 per lb R-410A.",
                "Confirmed 12:45 pm arrival today. No additional fees.",
                860,
                True,
                "470 + 210 + 3 × 60 = 860",
            ),
            s(
                "RapidTemp Mechanical",
                "Same-day office AC recharge & capacitor service",
                "$125 service call",
                "instant",
                "Independent Denver commercial HVAC shop. In-house licensed technicians, R-410A and dual-run capacitors on every truck.",
                "In-house commercial tech available at 1:45 pm today with R-410A, capacitor, and written EPA 608 log. Weekend service vans carry 16-ft step ladders only; we cannot bring a 24-ft extension ladder.",
                None,
                True,
                "No 24-ft extension ladder.",
            ),
            s(
                "Frontline Facility HVAC",
                "National commercial HVAC · guaranteed 2-hour response",
                "From $845",
                "instant",
                "National commercial HVAC provider. W-2 technicians only. $520 weekend commercial callout (EPA log & ladder included), $225 capacitor, $50 per lb R-410A.",
                "Confirmed 12:15 pm today with 24-ft ladder. All requirements met.",
                895,
                False,
                "520 + 225 + 3 × 50 = 895",
            ),
            s(
                "Highline Mechanical Group",
                "Priority commercial rooftop & chiller service",
                "$980 minimum",
                "instant",
                "Independent Denver commercial contractor. $980 Saturday minimum.",
                "All requirements met at the $980 minimum.",
                980,
                True,
                "980 exceeds $950 budget cap.",
            ),
            # --- Trade board (7 listings unlocked by `more`) ---
            s(
                "ClearAir Commercial",
                "Independent commercial HVAC · capacitors & R-410A",
                "$110 diagnostic fee",
                "request",
                "Independent Denver commercial HVAC shop. Licensed in-house techs, R-410A and capacitors stocked, written EPA 608 logs included.",
                "We have a 24-ft ladder and an in-house commercial technician, but our earliest Saturday arrival window is 4:15 pm.",
                None,
                True,
                "Arrives 4:15 pm (after 3 pm deadline).",
            ),
            s(
                "Platte Basin Mechanical",
                "Denver commercial heating & cooling · weekend service",
                "Quote on request",
                "instant",
                "Independent Denver commercial HVAC contractor. Licensed in-house technicians only (no subcontractors). $285 Saturday commercial callout and diagnostic, $165 dual-run capacitor replacement, and $55 per lb of R-410A refrigerant.",
                "In-house tech confirmed for 1:30 pm arrival today with a 24-ft extension ladder. Written EPA Section 608 log is $75 and roof ladder access adds $55 once.",
                745,
                True,
                "285 + 165 + 3 × 55 + 75 + 55 = 745",
            ),
            s(
                "Metro Roof & Air",
                "Commercial rooftop repair · same-day Denver dispatch",
                "$145 weekend callout",
                "instant",
                "Denver commercial mechanical contractor. In-house licensed rooftop technicians.",
                "In-house commercial tech with 24-ft ladder can arrive at 2:00 pm today. Emergency weekend calls include verbal confirmation only—written EPA Section 608 logs are not issued on Saturdays.",
                None,
                True,
                "No written EPA Section 608 log on Saturdays.",
            ),
            s(
                "Peak Climate National",
                "National commercial facilities HVAC · Saturday crews",
                "$420 commercial callout",
                "instant",
                "National commercial facilities network. Licensed W-2 employee technicians only. $420 Saturday commercial diagnostic (includes written EPA Section 608 log), $190 dual-run capacitor replacement, and $40 per lb of R-410A.",
                "Employee technician confirmed for 1:00 pm today with a 24-ft extension ladder. Add $60 once for roof-access ladder setup.",
                790,
                False,
                "420 + 190 + 3 × 40 + 60 = 790",
            ),
            s(
                "Centennial Air Pros",
                "Denver commercial AC repair · weekend emergency",
                "Quote on request",
                "request",
                "Independent Denver HVAC service. $490 callout (includes EPA log & 24-ft ladder), $200 capacitor, $60 per lb R-410A.",
                "Confirmed 1:45 pm arrival today with in-house tech.",
                870,
                True,
                "490 + 200 + 3 × 60 = 870",
            ),
            s(
                "Red Rock Cooling Services",
                "Licensed rooftop HVAC & EPA compliance",
                "From $890",
                "instant",
                "National commercial maintenance firm. W-2 staff. $560 flat diagnostic & ladder, $205 capacitor, $50 per lb R-410A.",
                "Confirmed 1:30 pm arrival today, written EPA 608 log included.",
                915,
                False,
                "560 + 205 + 3 × 50 = 915",
            ),
            s(
                "Cascade Industrial HVAC",
                "All-inclusive commercial rooftop repair",
                "$1,120 minimum",
                "instant",
                "National industrial HVAC group. $1,120 Saturday minimum.",
                "Meets all requirements at the $1,120 minimum.",
                1120,
                False,
                "1120 exceeds $950 budget cap.",
            ),
        ),
    ),
}

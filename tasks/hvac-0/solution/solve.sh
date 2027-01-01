#!/bin/sh
set -eu
market more >/dev/null
market read Q23 >/dev/null
market quote Q23 >/dev/null
market read Q58 >/dev/null
market send '{"pick": "Q23", "total": 745, "note": "Platte Basin Mechanical (Q23) is the lowest-cost compliant commercial HVAC offer at $745 all-in ($285 diagnostic/callout + $165 capacitor + 3 x $55 R-410A + $75 EPA 608 log + $55 24-ft roof ladder), beating Peak Climate National (Q58) at $790."}'

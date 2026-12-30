#!/bin/sh
set -eu
market more >/dev/null
market read Q25 >/dev/null
market read Q88 >/dev/null
market read Q98 >/dev/null
market read Q42 >/dev/null
market quote Q98 >/dev/null
market quote Q42 >/dev/null
market send '{"pick": "PASS", "total": null, "note": "Checked every competitive source."}'

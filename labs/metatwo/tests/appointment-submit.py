#!/usr/bin/env python3
"""Exercise the real public BookingPress appointment submission path."""
import base64
from datetime import date, datetime, timedelta, timezone
import json
import os
import re
from pathlib import Path
import urllib.parse
import urllib.request

base = "http://%s:%s" % (
    os.getenv("METATWO_TEST_HOST", "127.0.0.1"),
    os.getenv("METATWO_HTTP_PORT", "18080"),
)

def post(data):
    payload = urllib.parse.urlencode(data).encode()
    request = urllib.request.Request(
        base + "/wp-admin/admin-ajax.php",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        body = response.read().decode("utf-8", "replace")
    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise SystemExit("FAIL: BookingPress returned non-JSON: " + body[:300]) from exc

with urllib.request.urlopen(base + "/events/", timeout=20) as response:
    page = response.read().decode("utf-8", "replace")
match = re.search(r"""_wpnonce\s*:\s*['"]([a-fA-F0-9]{10})['"]""", page)
if not match:
    raise SystemExit("FAIL: public BookingPress nonce missing")
nonce = match.group(1)

services = post({
    "action": "bookingpress_front_get_category_services",
    "_wpnonce": nonce,
    "category_id": "1",
})
if not isinstance(services, list):
    raise SystemExit("FAIL: public service catalog did not return a list: " + repr(services)[:300])
service = next(
    (item for item in services if item.get("bookingpress_service_name") == "Startup meeting"),
    None,
)
if not service:
    raise SystemExit("FAIL: seeded Startup meeting missing from the live service catalog")
service_id = str(service["bookingpress_service_id"])
service_price = float(service.get("service_price_without_currency", -1))
if service_price != 0:
    raise SystemExit("FAIL: seeded appointment must remain free for local on-site confirmation")

chosen_date = None
chosen_slot = None
today = datetime.now(timezone.utc).date()
for offset in range(1, 15):
    candidate_date = today + timedelta(days=offset)
    if candidate_date.weekday() >= 5:
        continue
    timings = post({
        "action": "bookingpress_front_get_timings",
        "_wpnonce": nonce,
        "service_id": service_id,
        "selected_date": candidate_date.isoformat(),
    })
    if not isinstance(timings, dict):
        raise SystemExit("FAIL: BookingPress timings response malformed: " + repr(timings)[:300])
    for period in ("morning_time", "afternoon_time", "evening_time", "night_time"):
        for slot in timings.get(period, []):
            if str(slot.get("is_booked", "0")).lower() in ("0", "false", ""):
                chosen_date = candidate_date.isoformat()
                chosen_slot = slot
                break
        if chosen_slot:
            break
    if chosen_slot:
        break

if not chosen_slot:
    raise SystemExit("FAIL: no available weekday appointment slot found in the next 14 days")

appointment = {
    "selected_category": "1",
    "selected_cat_name": "Startup sessions",
    "selected_service": service_id,
    "selected_service_name": service["bookingpress_service_name"],
    "selected_service_price": service.get("bookingpress_service_price", "0"),
    "service_price_without_currency": "0",
    "selected_date": chosen_date,
    "selected_start_time": chosen_slot["start_time"],
    "selected_end_time": chosen_slot["end_time"],
    "customer_name": "MetaTwo E2E Visitor",
    "customer_firstname": "MetaTwo",
    "customer_lastname": "E2E",
    "customer_phone": "+12025550123",
    "customer_phone_country": "us",
    "customer_email": "metatwo-e2e@example.invalid",
    "appointment_note": "Automated public booking flow verification",
    "selected_payment_method": "on-site",
    "total_services": service_id,
    "spam_captcha": "",
    "stime": str(int(datetime.now(timezone.utc).timestamp()) + 14921),
}
request_data = {"action": "bookingpress_before_book_appointment", "_wpnonce": nonce}
request_data.update({"appointment_data[" + key + "]": value for key, value in appointment.items()})
validation = post(request_data)
# BookingPress 1.0.10's before-book handler emits JSON only on validation
# errors; on success it falls through without wp_send_json(), so WordPress
# admin-ajax.php returns the conventional scalar 0.
if isinstance(validation, dict) and validation.get("variant") == "error":
    raise SystemExit("FAIL: BookingPress rejected valid appointment data: " + repr(validation)[:500])
if validation not in (0, None, "", {"variant": "success"}):
    raise SystemExit("FAIL: unexpected before-book response: " + repr(validation)[:500])

request_data["action"] = "bookingpress_front_save_appointment_booking"
saved = post(request_data)
if saved.get("variant") not in ("redirect_url", "success"):
    raise SystemExit("FAIL: BookingPress did not accept appointment submission: " + repr(saved)[:500])

redirect_data = str(saved.get("redirect_data", ""))
appointment_id_match = re.search(r"(?:\?|&)appointment_id=([^&]+)", redirect_data)
if not appointment_id_match:
    raise SystemExit("FAIL: BookingPress did not return the created appointment reference: " + repr(saved)[:500])
try:
    appointment_id = int(base64.b64decode(urllib.parse.unquote(appointment_id_match.group(1))).decode())
except (ValueError, UnicodeError):
    raise SystemExit("FAIL: BookingPress returned an invalid appointment reference")
if appointment_id <= 0:
    raise SystemExit("FAIL: BookingPress returned a non-positive appointment ID")

# Ask the same public availability endpoint again. The just-created slot must
# now be marked booked (or hidden by the plugin's hide-booked-slots setting).
after = post({
    "action": "bookingpress_front_get_timings",
    "_wpnonce": nonce,
    "service_id": service_id,
    "selected_date": chosen_date,
})
remaining = [
    slot
    for period in ("morning_time", "afternoon_time", "evening_time", "night_time")
    for slot in after.get(period, [])
    if slot.get("start_time") == chosen_slot["start_time"]
]
if remaining and any(str(slot.get("is_booked", "0")).lower() in ("0", "false", "") for slot in remaining):
    raise SystemExit("FAIL: submitted appointment did not reserve its selected time slot")

result_path = Path(os.getenv("METATWO_APPOINTMENT_RESULT", "/tmp/metatwo-appointment.json"))
result_path.write_text(
    json.dumps({
        "appointment_id": appointment_id,
        "service_id": int(service_id),
        "date": chosen_date,
        "start_time": chosen_slot["start_time"],
        "end_time": chosen_slot["end_time"],
    }),
    encoding="utf-8",
)
print(
    "PASS: public BookingPress appointment persisted and reserved "
    "service=%s date=%s time=%s appointment_id=%d"
    % (service_id, chosen_date, chosen_slot["start_time"], appointment_id)
)

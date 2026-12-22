#!/usr/bin/env python3
"""Real desktop Chrome acceptance for BookingPress rendering and booking flow."""
from __future__ import annotations

import base64
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright, expect

BASE = os.getenv("METATWO_BASE_URL", "http://127.0.0.1:18080").rstrip("/")
OUT = Path(os.getenv("METATWO_BROWSER_ARTIFACT_DIR", "/tmp/metatwo-browser"))
OUT.mkdir(parents=True, exist_ok=True)
console_errors: list[str] = []
page_errors: list[str] = []
failed_requests: list[str] = []
bad_responses: list[str] = []
checks: list[str] = []


def passed(condition: bool, label: str) -> None:
    if not condition:
        raise AssertionError(label)
    checks.append(label)
    print("PASS: " + label, flush=True)


def capture(page, name: str) -> None:
    page.screenshot(path=str(OUT / (name + ".png")), full_page=True)


def choose_next_weekday() -> datetime.date:
    target = datetime.now(timezone.utc).date() + timedelta(days=1)
    while target.weekday() >= 5:
        target += timedelta(days=1)
    return target


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        booking_payloads: list[dict] = []

        def capture_booking_save(route) -> None:
            request = route.request
            if (
                request.method == "POST"
                and "action=bookingpress_front_save_appointment_booking" in (request.post_data or "")
            ):
                upstream = route.fetch()
                try:
                    payload = upstream.json()
                except Exception:
                    payload = {"raw": upstream.text()}
                booking_payloads.append({"status": upstream.status, "payload": payload})
                route.fulfill(response=upstream)
            else:
                route.continue_()

        page.route("**/wp-admin/admin-ajax.php", capture_booking_save)

        # BookingPress must return a same-origin relative confirmation path.
        # This preserves the actual target host and mapped port without relying
        # on a CI-only navigation rewrite.
        base_parts = urlsplit(BASE)
        page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        page.on(
            "requestfailed",
            lambda request: failed_requests.append(request.url + " :: " + str(request.failure))
            if "127.0.0.1" in request.url else None,
        )
        page.on(
            "response",
            lambda response: bad_responses.append(str(response.status) + " " + response.url)
            if response.status >= 400 and "127.0.0.1" in response.url else None,
        )
        try:
            response = page.goto(BASE + "/events/", wait_until="networkidle", timeout=45000)
            passed(bool(response and response.status == 200), "Events page returns HTTP 200 in desktop Chrome")
            page.wait_for_timeout(1800)

            state = page.evaluate("""() => {
              const root = document.querySelector('[id^="bookingpress_booking_form_"]');
              const styles = Array.from(document.styleSheets).map(sheet => ({
                href: sheet.href,
                rules: (() => { try { return sheet.cssRules.length; } catch (_) { return -1; } })()
              }));
              return {
                vueType: typeof window.Vue,
                elementType: typeof window.ELEMENT,
                vuecalType: typeof window.vuecal,
                appType: typeof window.app,
                rootFound: !!root,
                serviceCardCount: document.querySelectorAll('.bpa-front-module--service-item').length,
                rawVueMustache: /\\{\\{\\s*(?:service_details|cat_data|is_error_msg|time_details)\\./.test(root ? root.innerText : ''),
                bookingpressStyles: styles.filter(item => item.href && item.href.includes('bookingpress')),
                bodyTextSample: (root ? root.innerText : document.body.innerText).slice(0, 900)
              };
            }""")
            (OUT / "browser-state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            capture(page, "01-events-loaded")
            passed(state["rootFound"], "BookingPress form root exists")
            passed(state["vueType"] == "function", "BookingPress Vue runtime loaded")
            passed(state["elementType"] != "undefined", "BookingPress Element UI runtime loaded")
            passed(state["vuecalType"] != "undefined", "BookingPress calendar component loaded")
            passed(not state["rawVueMustache"], "Vue template expressions are rendered, not exposed as raw text")
            passed(
                any(item["rules"] > 0 for item in state["bookingpressStyles"]),
                "BookingPress stylesheets loaded with CSS rules",
            )

            service = page.locator(".bpa-front-module--service-item").filter(has_text="Startup meeting")
            expect(service).to_have_count(1, timeout=20000)
            expect(service).to_be_visible()
            service.click()
            date_panel = page.locator('.bpa-front-tabs--panel-body[data-id="2"]')
            expect(date_panel).to_have_class(re.compile(r"__bpa-is-active"))
            capture(page, "02-service-selected")
            passed(True, "Player selects Startup meeting and advances to Date & Time")

            target = choose_next_weekday()
            today = datetime.now(timezone.utc).date()
            expect(date_panel.locator(".bpa-front-loader-container:visible")).to_have_count(0, timeout=20000)
            if target.month != today.month:
                date_panel.locator(".vuecal__arrow--next:visible").first.click()
            calendar_snapshot = page.evaluate("""() => Array.from(document.querySelectorAll('.vuecal__cell')).map(cell => ({
              className: cell.className,
              label: cell.querySelector('.vuecal__cell-date')?.textContent?.trim() || '',
              text: cell.innerText.trim(),
              visible: !!(cell.getBoundingClientRect().width && cell.getBoundingClientRect().height)
            }))""")
            (OUT / "calendar-cells.json").write_text(json.dumps(calendar_snapshot, indent=2) + "\n", encoding="utf-8")
            day_cell = date_panel.locator(
                ".vuecal__cell:not(.vuecal__cell--out-of-scope):not(.vuecal__cell--disabled)"
            ).filter(has_text=re.compile(r"^%d$" % target.day)).first
            expect(day_cell).to_be_visible(timeout=10000)
            day_cell.click()
            expect(date_panel.locator(".bpa-front-loader-container:visible")).to_have_count(0, timeout=20000)
            slot = date_panel.locator(
                ".bpa-front--dt__ts-body--item:not(.__bpa-is-disabled) span:visible"
            ).first
            expect(slot).to_be_visible(timeout=20000)
            slot_text = slot.inner_text().strip()
            slot.click()
            customer_panel = page.locator(".bpa-front-module--basic-details")
            expect(customer_panel).to_be_visible()
            capture(page, "03-time-selected")
            passed(True, "Player selects a real available weekday and time slot")

            filled = {"firstname": False, "lastname": False, "email": False, "phone": False}
            items = customer_panel.locator(".el-form-item")
            for index in range(items.count()):
                item = items.nth(index)
                label_node = item.locator(".bpa-front-form-label")
                if not label_node.count():
                    continue
                label = label_node.inner_text().strip().lower()
                field = item.locator("input").first
                if "firstname" in label:
                    field.fill("MetaTwo")
                    filled["firstname"] = True
                elif "lastname" in label:
                    field.fill("Browser E2E")
                    filled["lastname"] = True
                elif "email" in label:
                    field.fill("metatwo-browser@example.invalid")
                    filled["email"] = True
                elif "phone" in label:
                    field.fill("+12025550124")
                    filled["phone"] = True
            note = customer_panel.locator("textarea")
            if note.count():
                note.first.fill("Chromium browser business-flow acceptance")
            passed(all(filled.values()), "Customer form accepts first name, last name, email and phone")
            capture(page, "04-customer-details")

            page.locator(
                '.bpa-front-tabs--panel-body[data-id="3"] .bpa-front-btn--primary'
            ).click()
            summary = page.locator(".bpa-front-module--booking-summary")
            expect(summary).to_be_visible()
            summary_text = summary.inner_text()
            summary_lower = summary_text.lower()
            passed("startup meeting" in summary_lower, "Summary displays the selected service")
            passed("metatwo" in summary_lower and "browser e2e" in summary_lower, "Summary displays the entered customer")
            passed(slot_text.split(" to ", 1)[0].lower() in summary_lower, "Summary displays the selected appointment time")
            capture(page, "05-booking-summary")

            submit_button = page.locator(
                '.bpa-front-tabs--panel-body[data-id="4"] .bpa-front-btn--primary'
            )
            with page.expect_response(
                lambda response: (
                    "admin-ajax.php" in response.url
                    and response.request.method == "POST"
                    and "action=bookingpress_front_save_appointment_booking" in (response.request.post_data or "")
                ),
                timeout=30000,
            ) as booking_response_info:
                submit_button.click()
            booking_response = booking_response_info.value
            if booking_response.status != 200:
                raise AssertionError(
                    "BookingPress save-appointment AJAX returned HTTP "
                    + str(booking_response.status)
                    + " at "
                    + booking_response.url
                )
            if not booking_payloads:
                raise AssertionError("BookingPress save response was not captured before browser navigation")
            booking_payload = booking_payloads[-1]["payload"]
            if not isinstance(booking_payload, dict):
                raise AssertionError("BookingPress save-appointment AJAX returned non-JSON object: " + repr(booking_payload))
            booking_data = booking_payload.get("data", booking_payload)
            if not isinstance(booking_data, dict):
                raise AssertionError("BookingPress save-appointment response has unexpected shape: " + json.dumps(booking_payload))
            redirect_url = booking_data.get("redirect_data") or booking_data.get("redirect_url") or ""
            if booking_data.get("variant") != "redirect_url" or not redirect_url:
                raise AssertionError("BookingPress did not return a confirmation redirect: " + json.dumps(booking_payload))
            redirect_parts = urlsplit(redirect_url)
            if redirect_parts.scheme or redirect_parts.netloc:
                raise AssertionError(
                    "BookingPress confirmation must be same-origin relative, not a frozen absolute URL: "
                    + json.dumps({"base": BASE, "redirect": redirect_url})
                )
            if redirect_parts.path != "/thank-you/":
                raise AssertionError(
                    "BookingPress confirmation path is unexpected: "
                    + json.dumps({"base": BASE, "redirect": redirect_url})
                )

            # The AJAX response body is captured by Playwright's route handler
            # before the page processes it, avoiding the CDP response-body
            # lifetime race caused by the subsequent top-level navigation.
            page.wait_for_url(re.compile(r"appointment_id="), timeout=30000)
            confirmation_parts = urlsplit(page.url)
            if (
                confirmation_parts.hostname != base_parts.hostname
                or confirmation_parts.port != base_parts.port
            ):
                raise AssertionError(
                    "BookingPress confirmation URL does not preserve the browser host/port: "
                    + json.dumps({
                        "current": BASE,
                        "confirmation": page.url,
                        "server_redirect": redirect_url,
                    })
                )
            (OUT / "booking-response.json").write_text(
                json.dumps({
                    "status": booking_payloads[-1]["status"],
                    "payload": booking_payload,
                    "server_redirect_url": redirect_url,
                    "confirmation_url": page.url,
                }, indent=2) + "\n",
                encoding="utf-8",
            )
            encoded_id = parse_qs(urlsplit(page.url).query).get("appointment_id", [""])[0]
            appointment_id = int(base64.b64decode(encoded_id).decode("ascii"))
            if appointment_id <= 0:
                raise AssertionError("BookingPress returned a non-positive appointment ID")
            result = {
                "appointment_id": appointment_id,
                "service": "Startup meeting",
                "date": target.isoformat(),
                "slot": slot_text,
            }
            (OUT / "browser-appointment.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            Path("/tmp/metatwo-browser-appointment.json").write_text(json.dumps(result) + "\n", encoding="utf-8")
            capture(page, "06-booking-confirmation")
            passed(True, "Real Chromium submitted a booking and received its appointment reference")

            if page_errors or failed_requests or bad_responses:
                raise AssertionError(
                    "Browser errors after business flow: "
                    + json.dumps({
                        "page_errors": page_errors,
                        "failed_requests": failed_requests,
                        "bad_responses": bad_responses,
                        "console_errors": console_errors,
                    })
                )
            (OUT / "browser-report.json").write_text(
                json.dumps({"checks": checks, "appointment": result}, indent=2) + "\n",
                encoding="utf-8",
            )
            print("METATWO CHROMIUM BOOKING FLOW PASSED", flush=True)
        except Exception:
            try:
                capture(page, "failure")
            except Exception:
                pass
            (OUT / "browser-failure.json").write_text(
                json.dumps({
                    "checks": checks,
                    "console_errors": console_errors,
                    "page_errors": page_errors,
                    "failed_requests": failed_requests,
                    "bad_responses": bad_responses,
                }, indent=2) + "\n",
                encoding="utf-8",
            )
            raise
        finally:
            browser.close()


if __name__ == "__main__":
    main()

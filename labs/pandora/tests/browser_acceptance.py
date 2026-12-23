#!/usr/bin/env python3
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://pandora.panda.ttp/pandora_console'
WEB_FLAG = 'TTP{pandora_console_event_6d3a91b8e4c2750f}'

def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.goto(BASE + '/', wait_until='domcontentloaded')
        assert page.locator('input[name="nick"]').count() == 1, 'Pandora login user field missing'
        assert page.locator('input[name="pass"]').count() == 1, 'Pandora login password field missing'
        page.locator('input[name="nick"]').fill('admin')
        page.locator('input[name="pass"]').fill('pandora')
        page.locator('input[type="submit"]').first.click()
        page.wait_for_load_state('domcontentloaded')
        page.wait_for_timeout(1200)
        body = page.locator('body').inner_text()
        assert 'pandora-core' in body or 'Pandora FMS' in body, 'login did not reach the Pandora console'
        assert 'logout' in page.content().lower(), 'authenticated navigation/logout control missing'

        page.goto(BASE + '/index.php?sec=estado&sec2=operation/agentes/estado_agente', wait_until='domcontentloaded')
        assert 'pandora-core' in page.locator('body').inner_text(), 'agent inventory did not render seeded agents'

        page.goto(BASE + '/index.php?sec=eventos&sec2=operation/events/events', wait_until='domcontentloaded')
        assert WEB_FLAG in page.locator('body').inner_text(), 'Web Flag event is not visible in the Events UI'

        page.goto(BASE + '/index.php?sec=reporting&sec2=operation/reporting/reports', wait_until='domcontentloaded')
        assert 'Daily Infrastructure Summary' in page.locator('body').inner_text(), 'normal report inventory did not render'
        page.screenshot(path='/artifacts/pandora-console-acceptance.png', full_page=True)
        print('PASS: Pandora login, agent inventory, event review and report inventory browser workflows')
        browser.close()

if __name__ == '__main__':
    main()

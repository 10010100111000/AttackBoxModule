#!/usr/bin/env python3
"""Normal Soccer browsing and own-account ticket checks. No exploit or Flag access."""
import json
import os
import re
import uuid
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from playwright.sync_api import sync_playwright, expect

PUBLIC = os.environ.get('SOCCER_PUBLIC_URL', 'http://soccer.trytopwn.test:8080').rstrip('/')
PORTAL = os.environ.get('SOCCER_PORTAL_URL', 'http://soc-player.soccer.trytopwn.test:8080').rstrip('/')
OUT = Path(os.environ.get('ARTIFACT_DIR', 'artifacts'))
OUT.mkdir(parents=True, exist_ok=True)
checks = []
errors = []

def ok(value, label):
    assert value, label
    checks.append(label)

def open_page(page, url, heading):
    response = page.goto(url, wait_until='networkidle')
    ok(response is not None and response.status == 200, urlsplit(url).path + ' returns HTTP200')
    expect(page.get_by_role('heading', name=heading, exact=True)).to_be_visible()

def snapshot(page, name):
    page.screenshot(path=str(OUT / (name + '.png')), full_page=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    context = browser.new_context(viewport={'width': 1440, 'height': 1000})
    page = context.new_page()
    page.on('pageerror', lambda error: errors.append(str(error)))
    routes = [
        ('/', 'Every match starts here.'),
        ('/news.html', 'News from the touchline.'),
        ('/season.html', 'One season. A shared routine.'),
        ('/stadium.html', 'A place for every supporter.'),
        ('/news/city-cup-final.html', 'City Cup Final — the final whistle.'),
        ('/news/derby-night.html', 'Derby Night — two sides, one city.'),
    ]
    for path, heading in routes:
        open_page(page, PUBLIC + path, heading)
        content = page.content()
        ok('soc-player.' not in content and '/tiny/' not in content,
           path + ' does not disclose hidden management or ticket entry points')
        links = page.locator('a[href]').evaluate_all('(nodes)=>nodes.map(a=>a.getAttribute("href"))')
        for href in set(links):
            ok(href and not href.startswith(('#', 'javascript:')), path + ' meaningful link ' + href)
            target = urljoin(PUBLIC + path, href)
            ok(urlsplit(target).netloc == urlsplit(PUBLIC).netloc, path + ' link stays on public host')
            ok(page.request.get(target).status == 200, path + ' reachable link ' + href)
        ok(page.request.get(PUBLIC + '/assets/public.css').status == 200, path + ' stylesheet loads')
    open_page(page, PUBLIC + '/', 'Every match starts here.')
    snapshot(page, 'soccer-public-home')
    for label, heading in [('News', 'News from the touchline.'), ('Season guide', 'One season. A shared routine.'), ('Stadium', 'A place for every supporter.')]:
        page.get_by_role('navigation', name='Club navigation').get_by_role('link', name=label, exact=True).click()
        expect(page.get_by_role('heading', name=heading, exact=True)).to_be_visible()
        snapshot(page, 'soccer-public-' + label.lower().replace(' ', '-'))
    ok(page.request.get(PUBLIC + '/player/check.html').status == 404,
       'Public host keeps the ticket interface private')

    open_page(page, PORTAL + '/', 'Every match starts here.')
    page.get_by_role('navigation').get_by_role('link', name='Match', exact=True).click()
    expect(page.get_by_role('heading', name='Matches', exact=True)).to_be_visible()
    expect(page.locator('#matches .card h2').first).to_be_visible()
    fixtures = page.request.get(PORTAL + '/api/matches')
    ok(fixtures.status == 200 and len(fixtures.json()) >= 1, 'Real match records load on the ticket host')
    snapshot(page, 'soccer-matches')
    page.get_by_role('navigation').get_by_role('link', name='Ticket Office', exact=True).click()
    page.wait_for_url('**/login')
    ok(page.request.get(PORTAL + '/api/me').status == 401, 'Anonymous ticket-account API is denied')
    page.get_by_role('link', name='Create an account', exact=True).click()
    username = 'reader_' + uuid.uuid4().hex[:8]
    password = 'ReaderTicket2026!'
    page.get_by_label('Username', exact=True).fill(username)
    page.get_by_label('Password', exact=True).fill(password)
    page.get_by_role('button', name='Create account', exact=True).click()
    page.wait_for_url('**/check')
    expect(page.locator('#supporter')).to_have_text('Signed in as ' + username)
    expect(page.locator('#ticket-number')).to_have_text(re.compile(r'^\d+$'))
    ticket = page.locator('#ticket-number').inner_text()
    profile = page.request.get(PORTAL + '/api/me').json()
    ok(profile['username'] == username and str(profile['ticket_id']) == ticket,
       'Registration persists the real account and assigned ticket')
    page.get_by_role('button', name='Check ticket', exact=True).click()
    expect(page.locator('#result')).to_have_text('Ticket Exists')
    ok(True, 'Browser validates its own assigned ticket through the real WebSocket')
    snapshot(page, 'soccer-ticket-office')
    cookies = context.cookies(PORTAL)
    ok(any(c['name'] == 'soccer.sid' and c['domain'] == urlsplit(PORTAL).hostname for c in cookies),
       'Supporter session belongs to the configured ticket host')
    ok(not any(c['name'] == 'soccer.sid' for c in context.cookies(PUBLIC)),
       'Public host does not receive the ticket-host session cookie')
    page.get_by_role('button', name='Sign out', exact=True).click()
    page.wait_for_url('**/login')
    ok(page.request.get(PORTAL + '/api/me').status == 401, 'Sign-out revokes the account API session')
    page.get_by_label('Username', exact=True).fill(username)
    page.get_by_label('Password', exact=True).fill(password)
    page.get_by_role('button', name='Sign in', exact=True).click()
    page.wait_for_url('**/check')
    expect(page.locator('#ticket-number')).to_have_text(ticket)
    ok(True, 'Reauthentication keeps the same persisted ticket')
    ok(not errors, 'No browser JavaScript errors: ' + '; '.join(errors))
    (OUT / 'soccer-desktop-review-report.json').write_text(json.dumps({
        'scope': 'Normal public information, member authentication and own-ticket validation only',
        'checks': checks, 'result': 'PASS', 'count': len(checks),
    }, ensure_ascii=False, indent=2) + '\n')
    print('SOCCER NORMAL DESKTOP PASS', len(checks), 'checks; no exploit or Flag access')
    context.close()
    browser.close()

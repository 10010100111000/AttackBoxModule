"""Initialize a shared lab CA using Burp itself and verify browser trust."""
import base64
from contextlib import contextmanager
import hashlib
import http.client
import http.server
import json
import os
from pathlib import Path
import signal
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zipfile
import xml.etree.ElementTree as ET

BURP_LAUNCHERS = (
    Path('/usr/share/burpsuite/BurpSuite'),
    Path('/usr/share/burpsuite/BurpSuiteCommunity'),
)
JAR_CANDIDATES = (
    Path('/usr/share/burpsuite/burpsuite.jar'),
    Path('/usr/share/burpsuite/burpsuite_community.jar'),
)
USER_CONFIG = Path('/usr/share/attackbox/burp-user-config.json')
PUBLIC_CA = Path('/usr/share/attackbox/burp-ca.der')
POLICY_PATH = Path('/etc/chromium/policies/managed/attackbox.json')
HOME_CA = Path('.local/share/attackbox/burp-ca.der')
FOXYPROXY_EXTENSION_ID = 'gcknhkkoolaabfmlnjonogaaifnjlfnp'
PAGE_TITLE = 'AttackBox Chromium OK'


def find_burp_jar(candidates=JAR_CANDIDATES):
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f'Burp JAR not found in {[str(path) for path in candidates]}')


def burp_command(home):
    """Use the same native launcher as the desktop, falling back to a valid JAR."""
    for launcher in BURP_LAUNCHERS:
        if launcher.is_file() and os.access(launcher, os.X_OK):
            return [str(launcher)], {
                'INSTALL4J_ADD_VM_PARAMS': (
                    f'-Djava.awt.headless=true -Duser.home={home} '
                    f'-Djava.util.prefs.userRoot={home}'
                ),
            }
    jar = find_burp_jar()
    if not zipfile.is_zipfile(jar):
        raise RuntimeError(f'Burp JAR is not a readable ZIP archive: {jar}')
    return ['/usr/bin/java', '-Djava.awt.headless=true',
            f'-Duser.home={home}', f'-Djava.util.prefs.userRoot={home}',
            '-jar', str(jar)], {}


def stop(process):
    if process.poll() is None:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()


@contextmanager
def proxy(home, initialize=False):
    # Never silently connect to an unrelated proxy already using this port.
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(('127.0.0.1', 8080))
    command, extra_environment = burp_command(home)
    arguments = command + ['--disable-auto-update',
                           f'--user-config-file={USER_CONFIG}']
    print(f'Initializing Burp via {command[0]}', flush=True)
    if initialize:
        arguments.append('--use-defaults')
    home.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, HOME=str(home), XDG_CACHE_HOME=str(home / '.cache'))
    environment.update(extra_environment)
    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(arguments, stdin=subprocess.PIPE, stdout=log,
                                   stderr=subprocess.STDOUT, start_new_session=True, env=environment)
        try:
            # Burp 2026.11 may request EULA acceptance again even after
            # initialization. The owner authorizes acceptance in this image.
            # Keep the input available for both seed and restart verification.
            process.stdin.write(b'y\n')
            process.stdin.close()
            client = urllib.request.build_opener(urllib.request.ProxyHandler(
                {'http': 'http://127.0.0.1:8080'}))
            deadline = time.monotonic() + 90
            last_error = ''
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(f'Burp exited before its proxy became ready (exit code {process.returncode})')
                try:
                    with client.open('http://burp/cert', timeout=2) as response:
                        certificate = response.read(1024 * 1024)
                    # Reject proxy error pages before trusting the response.
                    subprocess.run(['openssl', 'x509', '-inform', 'DER', '-noout'],
                                   input=certificate, check=True, capture_output=True)
                    break
                except (OSError, ValueError, subprocess.CalledProcessError) as error:
                    last_error = str(error)
                    time.sleep(0.25)
            else:
                raise RuntimeError(f'Burp proxy startup timed out: {last_error}')
            yield certificate
        except Exception:
            log.seek(max(0, log.seek(0, 2) - 4096))
            print(log.read().decode(errors='replace'), file=sys.stderr)
            raise
        finally:
            stop(process)


def retain_seed_preferences(home):
    """Keep the actual CA and accepted terms; discard build-device identities."""
    directory = home / '.java/.userPrefs/burp'
    prefs = directory / 'prefs.xml'
    if not prefs.is_file():
        raise RuntimeError(f'Burp preferences missing at {prefs}; cannot verify CA persistence')
    root = ET.parse(prefs).getroot()
    entries = {entry.get('key'): entry for entry in root.findall('entry')}
    # --use-defaults can start Burp without writing the EULA preference.
    # Require its real CA, but never manufacture an accepted-license flag.
    required = {'caCert'}
    if not required <= entries.keys() or any(not entries[key].get('value') for key in required):
        raise RuntimeError(f'Burp did not persist its CA certificate; preference keys: {sorted(entries)}')
    if entries.get('eulacommunity') is None or not entries['eulacommunity'].get('value'):
        print('Burp did not persist EULA acceptance; interactive acceptance may be required', file=sys.stderr)
    for entry in list(root):
        if entry.get('key') not in required | {'eulacommunity', 'free.suite.feedbackReportingEnabled'}:
            root.remove(entry)
    prefs.write_text('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
                     '<!DOCTYPE map SYSTEM "http://java.sun.com/dtd/preferences.dtd">\n'
                     + ET.tostring(root, encoding='unicode') + '\n')
    prefs.chmod(0o600)
    # Other nodes contain window geometry and other initialization state.
    for child in directory.iterdir():
        if child.is_dir():
            shutil.rmtree(child)


def initialize(home):
    with proxy(home, initialize=True) as certificate:
        destination = home / HOME_CA
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(certificate)
    retain_seed_preferences(home)
    print('Burp generated and persisted shared CA:', hashlib.sha256(certificate).hexdigest())


@contextmanager
def https_fixture():
    class Page(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = (f'<!doctype html><title>Loading</title>'
                    f'<script>document.title="{PAGE_TITLE}"</script>').encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                        '-keyout', str(temp / 'key.pem'), '-out', str(temp / 'cert.pem'),
                        '-days', '1', '-subj', '/CN=localhost'], check=True, capture_output=True)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(temp / 'cert.pem', temp / 'key.pem')
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Page)
        server.socket = context.wrap_socket(server.socket, server_side=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


def trusted_ca_context(certificate):
    # An explicit lab trust anchor, with signature and hostname verification.
    # create_default_context() also imports the OS roots and, on Python 3.13,
    # enables additional strict-profile checks not required by browser trust.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(certificate))
    return context


def _ws_send_frame(connection, opcode, payload):
    mask = os.urandom(4)
    header = bytearray([0x80 | opcode])
    length = len(payload)
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack('>H', length))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack('>Q', length))
    masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
    connection.sendall(bytes(header) + mask + masked)


def cdp_evaluate(ws_url, expression, timeout=15):
    """Run a JS expression (awaiting promises) on a CDP target via stdlib RFC6455 WebSocket."""
    parsed = urllib.parse.urlparse(ws_url)
    if parsed.scheme != 'ws':
        raise ValueError(f'Unsupported CDP WebSocket scheme: {parsed.scheme}')
    host = parsed.hostname
    port = parsed.port or 80
    path = parsed.path + (f'?{parsed.query}' if parsed.query else '')
    key = base64.b64encode(os.urandom(16)).decode('ascii')
    expected_accept = base64.b64encode(
        hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode('ascii')).digest()
    ).decode('ascii')

    with socket.create_connection((host, port), timeout=timeout) as connection:
        connection.settimeout(timeout)
        handshake = (
            f'GET {path} HTTP/1.1\r\n'
            f'Host: {host}:{port}\r\n'
            'Upgrade: websocket\r\n'
            'Connection: Upgrade\r\n'
            f'Sec-WebSocket-Key: {key}\r\n'
            'Sec-WebSocket-Version: 13\r\n\r\n'
        ).encode('ascii')
        connection.sendall(handshake)

        buffer = bytearray()
        while b'\r\n\r\n' not in buffer:
            chunk = connection.recv(4096)
            if not chunk:
                raise RuntimeError('CDP WebSocket handshake closed unexpectedly')
            buffer.extend(chunk)
        header_end = buffer.index(b'\r\n\r\n') + 4
        raw_headers = bytes(buffer[:header_end]).decode('latin-1')
        del buffer[:header_end]

        lines = raw_headers.split('\r\n')
        if ' 101 ' not in lines[0]:
            raise RuntimeError(f'CDP WebSocket upgrade failed: {lines[0]}')
        headers = {}
        for line in lines[1:]:
            if ':' in line:
                name, value = line.split(':', 1)
                headers[name.strip().lower()] = value.strip()
        if headers.get('sec-websocket-accept') != expected_accept:
            raise RuntimeError('CDP WebSocket accept header mismatch')

        def read_exact(count):
            while len(buffer) < count:
                chunk = connection.recv(max(4096, count - len(buffer)))
                if not chunk:
                    raise RuntimeError('CDP WebSocket closed before frame completed')
                buffer.extend(chunk)
            data = bytes(buffer[:count])
            del buffer[:count]
            return data

        request_id = 1
        message = json.dumps({
            'id': request_id,
            'method': 'Runtime.evaluate',
            'params': {
                'expression': expression,
                'awaitPromise': True,
                'returnByValue': True,
            },
        }).encode('utf-8')
        _ws_send_frame(connection, 0x01, message)

        fragments = bytearray()
        while True:
            b0, b1 = read_exact(2)
            fin = bool(b0 & 0x80)
            opcode = b0 & 0x0F
            masked = bool(b1 & 0x80)
            length = b1 & 0x7F
            if length == 126:
                (length,) = struct.unpack('>H', read_exact(2))
            elif length == 127:
                (length,) = struct.unpack('>Q', read_exact(8))
            mask_key = read_exact(4) if masked else None
            payload = read_exact(length)
            if mask_key:
                payload = bytes(byte ^ mask_key[index % 4] for index, byte in enumerate(payload))

            if opcode == 0x09:  # ping
                _ws_send_frame(connection, 0x0A, payload)
                continue
            if opcode == 0x08:  # close
                raise RuntimeError('CDP WebSocket closed before evaluation returned')
            if opcode == 0x0A:  # pong
                continue
            if opcode in (0x01, 0x00):
                fragments.extend(payload)
                if not fin:
                    continue
                response = json.loads(fragments.decode('utf-8'))
                fragments.clear()
                if response.get('id') != request_id:
                    continue
                if 'error' in response:
                    raise RuntimeError(f"CDP error: {response['error']}")
                result = response.get('result', {})
                if 'exceptionDetails' in result:
                    raise RuntimeError(f"CDP JS exception: {result['exceptionDetails']}")
                return result.get('result', {}).get('value')


def verify_browser(home):
    expected = PUBLIC_CA.read_bytes()
    policy = json.loads(POLICY_PATH.read_text(encoding='utf-8'))
    if policy.get('CACertificates') != [base64.b64encode(expected).decode('ascii')]:
        raise RuntimeError('Chromium CACertificates policy does not match golden Burp CA')
    foxy_settings = policy.get('ExtensionSettings', {}).get(FOXYPROXY_EXTENSION_ID, {})
    if foxy_settings.get('toolbar_pin') != 'default_pinned':
        raise RuntimeError('FoxyProxy is not pinned to the Chromium toolbar by policy')

    with proxy(home) as certificate, https_fixture() as port:
        if certificate != expected:
            raise RuntimeError('Restarted Burp is not using the golden shared CA')
        # Verify a real TLS handshake and response through Burp, without -k.
        context = trusted_ca_context(expected)
        connection = http.client.HTTPSConnection('127.0.0.1', 8080, timeout=15, context=context)
        try:
            connection.set_tunnel('localhost', port)
            connection.request('GET', '/')
            response = connection.getresponse()
            if response.status != 200 or PAGE_TITLE.encode() not in response.read():
                raise RuntimeError('HTTPS response through Burp did not match the fixture')
        finally:
            connection.close()
        # Verify OS trust store via curl without -k.
        curl_result = subprocess.run(
            ['curl', '--fail', '--silent', '--show-error', '--proxy', 'http://127.0.0.1:8080',
             f'https://localhost:{port}/'],
            check=True, capture_output=True, text=True, timeout=15,
        )
        if PAGE_TITLE not in curl_result.stdout:
            raise RuntimeError('curl HTTPS response through Burp did not match the fixture')

        with open('/var/log/attackbox-check/chromium.log', 'wb') as log:
            browser = subprocess.Popen([
                'chromium', '--no-first-run', '--no-default-browser-check',
                '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0',
                'about:blank'],
                stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                wait_browser(browser, home, port)
            finally:
                stop(browser)
    print('Burp restart, system CA, Chromium CA trust, extensions and FoxyProxy toggle passed')


def _cdp_open(client, debug_port, url):
    request = urllib.request.Request(f'http://127.0.0.1:{debug_port}/json/new?{url}', method='PUT')
    with client.open(request, timeout=5) as response:
        return json.load(response)


def wait_browser(browser, home, port):
    policy = json.loads(POLICY_PATH.read_text(encoding='utf-8'))
    extensions = [item.split(';')[0] for item in policy['ExtensionInstallForcelist']]
    profile = home / '.config/chromium'
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + 120
    last_error = ''
    debug_port = None
    while time.monotonic() < deadline:
        if browser.poll() is not None:
            raise RuntimeError('Chromium exited before acceptance completed')
        try:
            debug_port = int((profile / 'DevToolsActivePort').read_text().splitlines()[0])
            with client.open(f'http://127.0.0.1:{debug_port}/json/list', timeout=2) as response:
                json.load(response)
            if not all(any((profile / 'Default/Extensions' / item).glob('*/manifest.json'))
                       for item in extensions):
                raise RuntimeError('Required Chromium extensions are not installed')
            break
        except (OSError, ValueError, RuntimeError) as error:
            last_error = str(error)
            time.sleep(0.25)
    else:
        raise RuntimeError(f'Chromium extensions timed out: {last_error}')

    popup_url = f'chrome-extension://{FOXYPROXY_EXTENSION_ID}/content/popup.html'
    popup_target = _cdp_open(client, debug_port, popup_url)
    popup_ws = popup_target['webSocketDebuggerUrl']

    while time.monotonic() < deadline:
        if browser.poll() is not None:
            raise RuntimeError('Chromium exited while checking FoxyProxy')
        try:
            ready = cdp_evaluate(
                popup_ws,
                '''(async () => {
                  const radio = document.querySelector('input[name="server"][value="127.0.0.1:8080"]');
                  if (!radio || typeof chrome === 'undefined' || !chrome.storage || !chrome.storage.local) return null;
                  const stored = await chrome.storage.local.get(null);
                  return {
                    mode: stored.mode,
                    managed: !!stored.managed,
                    bodyManaged: document.body.classList.contains('managed'),
                    data: stored.data || [],
                  };
                })()''',
            )
            if ready is None:
                time.sleep(0.25)
                continue
            burp_entries = [
                item for item in ready['data']
                if item.get('active') and item.get('type') == 'http'
                and item.get('title') == 'Burp'
                and item.get('hostname') == '127.0.0.1'
                and str(item.get('port')) == '8080'
            ]
            if ready['mode'] != 'disable':
                raise RuntimeError(f"Expected FoxyProxy initial mode 'disable', got {ready['mode']!r}")
            if ready['managed'] or ready['bodyManaged']:
                raise RuntimeError('FoxyProxy must remain user-editable, not locked by storage.managed')
            if not burp_entries:
                raise RuntimeError(f"Missing preconfigured Burp entry in FoxyProxy: {ready['data']!r}")
            break
        except (OSError, ValueError, RuntimeError) as error:
            if 'Expected FoxyProxy' in str(error) or 'must remain user-editable' in str(error) or 'Missing preconfigured' in str(error):
                raise
            last_error = str(error)
            time.sleep(0.25)
    else:
        raise RuntimeError(f'FoxyProxy popup check timed out: {last_error}')

    # Toggle Burp ON through the real popup UI and confirm Chrome proxy settings switch.
    cdp_evaluate(
        popup_ws,
        '''(() => {
          const radio = document.querySelector('input[name="server"][value="127.0.0.1:8080"]');
          if (!radio) throw new Error('Burp radio button missing');
          radio.click();
          return true;
        })()''',
    )
    proxy_state = None
    while time.monotonic() < deadline:
        proxy_state = cdp_evaluate(
            popup_ws,
            '''(async () => (await chrome.proxy.settings.get({})).value)()''',
        )
        single = (proxy_state or {}).get('rules', {}).get('singleProxy', {})
        if (proxy_state or {}).get('mode') == 'fixed_servers' and single.get('host') == '127.0.0.1' and single.get('port') == 8080:
            break
        time.sleep(0.25)
    else:
        raise RuntimeError(f'FoxyProxy did not activate Burp proxy settings: {proxy_state!r}')

    _cdp_open(client, debug_port, f'https://localhost:{port}/')
    observed_pages = []
    while time.monotonic() < deadline:
        if browser.poll() is not None:
            raise RuntimeError('Chromium exited before loading proxied HTTPS page')
        try:
            with client.open(f'http://127.0.0.1:{debug_port}/json/list', timeout=2) as response:
                pages = json.load(response)
            observed_pages = [{key: page.get(key) for key in ('type', 'title', 'url')} for page in pages]
            if any(page.get('title') == PAGE_TITLE for page in pages):
                return
            last_error = 'Chromium did not load the intercepted HTTPS page'
        except (OSError, ValueError, RuntimeError) as error:
            last_error = str(error)
        time.sleep(0.25)
    raise RuntimeError(f'Chromium acceptance timed out: {last_error}; pages={json.dumps(observed_pages)}')


if __name__ == '__main__':
    if os.geteuid() == 0:
        raise SystemExit('Run as the box user')
    if sys.argv[1:] == ['initialize']:
        initialize(Path.home())
    elif sys.argv[1:] == ['verify-browser']:
        verify_browser(Path.home())
    else:
        raise SystemExit('Usage: burp_ca.py initialize|verify-browser')

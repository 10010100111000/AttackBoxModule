import base64
import hashlib
import importlib.util
import json
import os
import signal
from pathlib import Path
import socket
import struct
import subprocess
import shutil
import ssl
import http.client
import tempfile
import threading
import time
import unittest
import urllib.request
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('artifact', ROOT / 'artifact.py')
artifact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(artifact)


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.parts = [self.root / f'attackbox-golden.btrfs.zst.part-{i:02d}' for i in range(2)]
        for index, part in enumerate(self.parts):
            part.write_bytes(f'part {index}'.encode())
        self.manifest = artifact.create(self.root, '1.0.0', 'a' * 40)

    def tearDown(self):
        self.temp.cleanup()

    def test_ordered_parts_and_checksums(self):
        self.assertEqual(artifact.verify(self.manifest), self.parts)
        sums = (self.root / 'attackbox-golden.sha256').read_text()
        self.assertIn(artifact.checksum(self.parts[0]), sums)

    def test_corruption_is_rejected_before_receive(self):
        self.parts[0].write_bytes(b'broken')
        with self.assertRaisesRegex(ValueError, 'Checksum'):
            artifact.verify(self.manifest)

    def test_path_traversal_and_reordering_are_rejected(self):
        original = self.manifest.read_text()
        for name in ['../outside', self.parts[1].name]:
            data = json.loads(original)
            data['parts'][0]['name'] = name
            self.manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'name or order'):
                artifact.verify(self.manifest)

    def test_missing_and_symlinked_parts_are_rejected(self):
        self.parts[0].unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            artifact.verify(self.manifest)
        self.parts[0].symlink_to(self.parts[1])
        with self.assertRaisesRegex(ValueError, 'Missing'):
            artifact.verify(self.manifest)

    def test_unlisted_stale_parts_are_not_received(self):
        (self.root / 'attackbox-golden.btrfs.zst.part-99').write_text('stale')
        self.assertEqual(artifact.verify(self.manifest), self.parts)

    def test_empty_artifacts_and_invalid_versions_fail(self):
        for version in ['../escape', '01.0.0', '1.0', 'latest', '1.0.0;false']:
            with self.subTest(version=version), self.assertRaises(ValueError):
                artifact.validate_version(version)
        for path in self.parts:
            path.unlink()
        with self.assertRaisesRegex(ValueError, 'part count'):
            artifact.create(self.root, '1.0.0', 'a' * 40)


class MountTests(unittest.TestCase):
    def shell(self, command):
        return subprocess.run(['bash', '-c', 'source "$1"\n' + command,
                               '_', str(ROOT / 'mounts.sh')], capture_output=True, text=True)

    def test_partial_mount_failure_still_unmounts_prior_mounts_in_reverse(self):
        result = self.shell('''
mount() { [[ "${!#}" != failing ]]; }
mountpoint() { return 0; }
umount() { printf '%s\n' "$1"; }
mount_image proc first
mount_image sys second
mount_image dev failing || true
unmount_image
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['second', 'first'])

    def test_failed_unmount_is_reported(self):
        result = self.shell('MOUNTS=(busy); mountpoint() { return 0; }; umount() { return 1; }; unmount_image')
        self.assertNotEqual(result.returncode, 0)


class DesktopTests(unittest.TestCase):
    def test_directories_and_menu_overrides(self):
        spec = importlib.util.spec_from_file_location('desktop', ROOT / 'desktop_defaults.py')
        desktop = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(desktop)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / 'box'
            applications = root / 'applications'
            applications.mkdir()
            autostart = root / 'autostart'
            autostart.mkdir()
            (autostart / 'mate-power-manager.desktop').write_text(
                '[Desktop Entry]\nType=Application\nName=Power Manager\nExec=mate-power-manager\n')
            (applications / 'vncconfig.desktop').write_text('[Desktop Entry]\nType=Application\nName=VNC settings\nExec=vncconfig -iconic\n')
            (applications / 'chromium.desktop').write_text('[Desktop Entry]\nExec=chromium\n')
            (applications / 'firefox-selector.desktop').write_text('[Desktop Entry]\nType=Application\nName=Firefox\nExec=firefox-selector\n')
            (home / '.config').mkdir(parents=True)
            (home / '.config/upstream.conf').write_text('original settings')
            local_apps = home / '.local/share/applications'
            local_apps.mkdir(parents=True)
            (local_apps / 'firefox.desktop').write_text(
                '[Desktop Entry]\nType=Application\nName=Firefox\nExec=firefox-selector %u\n')
            (local_apps / 'codium.desktop').write_text(
                '[Desktop Entry]\nType=Application\nName=Codium\nExec=/nonexistent/codium %U\n')
            (home / '.config/autostart').mkdir()
            (home / '.config/autostart/mate-user-share.desktop').write_text(
                '[Desktop Entry]\nType=Application\nName=File sharing\nExec=/usr/lib/mate-user-share/mate-user-share\n')
            (home / '.config/gtk-3.0').mkdir()
            (home / '.config/gtk-3.0/settings.ini').write_text(
                '[Settings]\ngtk-font-name=Noto Sans 10\ngtk-modules=colorreload-gtk-module:atk-bridge\n')
            for name in ['attackbox-burpsuite.desktop', 'burpsuite.desktop']:
                (applications / name).write_text('[Desktop Entry]\nExec=burpsuite\n')
            desktop.configure(home, applications, autostart_sources=autostart)
            desktop.configure(home, applications, autostart_sources=autostart)
            self.assertTrue((home / '.local/share/applications/vncconfig.desktop').exists())
            self.assertFalse((home / '.local/share/applications/chromium.desktop').exists())
            self.assertIn('Hidden=true', (home / '.local/share/applications/firefox-selector.desktop').read_text())
            self.assertIn('Hidden=true', (local_apps / 'firefox.desktop').read_text())
            self.assertIn('TryExec=/nonexistent/codium', (local_apps / 'codium.desktop').read_text())
            self.assertIn('Name=Firefox', (home / '.local/share/applications/firefox-selector.desktop').read_text())
            self.assertEqual((home / '.config/upstream.conf').read_text(), 'original settings')
            gtk = (home / '.config/gtk-3.0/settings.ini').read_text()
            self.assertNotIn('colorreload-gtk-module', gtk)
            self.assertIn('atk-bridge', gtk)
            self.assertIn('Noto Sans 10', gtk)
            self.assertIn('Hidden=true', (home / '.config/autostart/mate-power-manager.desktop').read_text())
            entry = (home / '.config/autostart/mate-power-manager.desktop').read_text()
            self.assertIn('Name=Power Manager', entry)
            self.assertIn('X-MATE-Autostart-enabled=false', entry)
            self.assertIn('Hidden=true', (home / '.config/autostart/mate-user-share.desktop').read_text())
            self.assertTrue((home / 'Public').is_dir())
            self.assertIn('XDG_PUBLICSHARE_DIR="$HOME/Public"', (home / '.config/user-dirs.dirs').read_text())
            self.assertEqual((home / '.config/user-dirs.locale').read_text(), 'en_US\n')
            self.assertTrue((home / 'Desktop/chromium.desktop').is_file())
            self.assertTrue((home / 'Desktop/burpsuite.desktop').is_file())
            self.assertFalse((home / 'Desktop/attackbox-burpsuite.desktop').exists())
            defaults = (home / '.config/mimeapps.list').read_text()
            self.assertIn('image/webp=eom.desktop;', defaults)
            self.assertIn('text/plain=geany.desktop;', defaults)
            self.assertEqual(defaults.count('text/html='), 1)

    def test_parrot_burp_category_uses_the_configured_launcher(self):
        spec = importlib.util.spec_from_file_location('desktop', ROOT / 'desktop_defaults.py')
        desktop = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(desktop)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            applications = root / 'applications'
            applications.mkdir()
            (applications / 'burpsuite.desktop').write_text(
                '[Desktop Entry]\nType=Application\nName=Burp\nExec=/usr/local/bin/burpsuite %U\n')
            (applications / 'parrot-burpsuite.desktop').write_text(
                '[Desktop Entry]\nType=Application\nName=Burp\nExec=/usr/bin/burpsuite\nCategories=03-06-web-application-proxies;top10;\n')
            desktop.configure_applications(root / 'home', applications)
            entry = (root / 'home/.local/share/applications/parrot-burpsuite.desktop').read_text()
            self.assertIn('Exec=/usr/local/bin/burpsuite %U', entry)
            self.assertIn('Categories=03-06-web-application-proxies;top10;', entry)


class BurpProfileTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('burp_ca', ROOT / 'burp_ca.py')
        self.burp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.burp)

    def test_seed_keeps_ca_and_license_without_device_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            directory = home / '.java/.userPrefs/burp'
            directory.mkdir(parents=True)
            (directory / 'community').mkdir()
            (directory / 'community/window-state').write_text('build only')
            prefs = directory / 'prefs.xml'
            prefs.write_text('<map MAP_XML_VERSION="1.0">'
                             '<entry key="caCert" value="test-private-key"/>'
                             '<entry key="eulacommunity" value="accepted"/>'
                             '<entry key="global.suite.deviceId" value="build-device"/>'
                             '</map>')
            self.burp.retain_seed_preferences(home)
            result = {entry.get('key'): entry.get('value') for entry in ET.parse(prefs).getroot()}
            self.assertEqual(result, {'caCert': 'test-private-key', 'eulacommunity': 'accepted'})
            self.assertEqual(prefs.stat().st_mode & 0o777, 0o600)
            self.assertFalse((directory / 'community').exists())
            self.assertIn('<!DOCTYPE map SYSTEM', prefs.read_text())

    def test_burp_restart_and_desktop_launcher_handle_eula_prompt(self):
        # Burp 2026.11 can ask again after its CA has been persisted.
        import inspect
        source = inspect.getsource(self.burp.proxy)
        self.assertIn("process.stdin.write(b'y\\n')", source)
        launcher = (ROOT / 'bin/burpsuite').read_text()
        self.assertEqual(launcher.count('< <(printf "y\\n")'), 2)
        self.assertIn('INSTALL4J_ADD_VM_PARAMS', launcher)

    def test_tls_context_only_trusts_selected_ca(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                            '-keyout', str(temp / 'key.pem'), '-out', str(temp / 'ca.pem'),
                            '-days', '1', '-subj', '/CN=Test CA'], check=True, capture_output=True)
            certificate = ssl.PEM_cert_to_DER_cert((temp / 'ca.pem').read_text())
            context = self.burp.trusted_ca_context(certificate)
            self.assertTrue(context.check_hostname)
            self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
            self.assertEqual(context.get_ca_certs(binary_form=True), [certificate])
            with self.burp.https_fixture() as port:
                connection = http.client.HTTPSConnection('localhost', port, timeout=5, context=context)
                try:
                    with self.assertRaises(ssl.SSLCertVerificationError):
                        connection.request('GET', '/')
                finally:
                    connection.close()

    def test_missing_ca_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            directory = home / '.java/.userPrefs/burp'
            directory.mkdir(parents=True)
            (directory / 'prefs.xml').write_text('<map><entry key="eulacommunity" value="accepted"/></map>')
            with self.assertRaisesRegex(RuntimeError, 'did not persist'):
                self.burp.retain_seed_preferences(home)

    def test_find_burp_jar_prefers_current_name_with_legacy_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            current = root / 'burpsuite.jar'
            legacy = root / 'burpsuite_community.jar'
            with self.assertRaises(FileNotFoundError):
                self.burp.find_burp_jar((current, legacy))
            legacy.write_bytes(b'legacy')
            self.assertEqual(self.burp.find_burp_jar((current, legacy)), legacy)
            current.write_bytes(b'current')
            self.assertEqual(self.burp.find_burp_jar((current, legacy)), current)


class SourceTests(unittest.TestCase):
    def test_packages_are_unique_concrete_names(self):
        for file in ['packages.txt', 'desktop-packages.txt', 'remove-packages.txt']:
            with self.subTest(file=file):
                packages = [line.split('#')[0].strip() for line in (ROOT / file).read_text().splitlines()]
                packages = [name for name in packages if name]
                self.assertEqual(len(packages), len(set(packages)))
                for name in packages:
                    self.assertRegex(name, r'^[a-z0-9][a-z0-9+.-]+$')

    def test_selected_toolset_and_browser(self):
        packages = {line.split('#')[0].strip() for line in (ROOT / 'packages.txt').read_text().splitlines()}
        removed = {line.split('#')[0].strip() for line in (ROOT / 'remove-packages.txt').read_text().splitlines()}
        self.assertTrue({'chromium', 'chromium-sandbox', 'burpsuite', 'geany', 'freerdp3-x11',
                         'postgresql-client', 'golang-go', 'nodejs', 'npm', 'enum4linux',
                         'enum4linux-ng', 'parrot-menu'} <= packages)
        self.assertFalse({'firefox-esr', 'webext-foxyproxy', 'parrot-interface-common',
                          'parrot-updater', 'caido', 'bloodhound',
                          'remmina', 'kerberoast'} & packages)
        self.assertNotIn('enum4linux', removed)

    def test_browser_policies_install_distinct_extensions(self):
        policy = json.loads((ROOT / 'chromium-policy.json').read_text())
        entries = policy['ExtensionInstallForcelist']
        ids = [entry.split(';')[0] for entry in entries]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 3)
        for entry in entries:
            self.assertRegex(entry, r'^[a-p]{32};https://clients2\.google\.com/service/update2/crx$')
        self.assertFalse(policy['BackgroundModeEnabled'])
        self.assertEqual(policy['BrowserSignin'], 0)
        self.assertEqual(
            policy['ExtensionSettings']['gcknhkkoolaabfmlnjonogaaifnjlfnp']['toolbar_pin'],
            'default_pinned',
        )

    @unittest.skipUnless(shutil.which('dconf'), 'dconf compiler is unavailable')
    def test_mate_defaults_compile(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            source = path / 'defaults'
            source.mkdir()
            shutil.copyfile(ROOT / 'mate-defaults.ini', source / 'attackbox')
            subprocess.run(['dconf', 'compile', str(path / 'compiled'), str(source)], check=True)

    def test_mate_panel_layout(self):
        layout = (ROOT / 'attackbox.layout').read_text()
        self.assertIn('[Toplevel top]', layout)
        self.assertIn('[Object chromium-launcher]', layout)
        self.assertIn('[Object terminal-launcher]', layout)
        self.assertIn('[Object burp-launcher]', layout)
        self.assertIn("default-layout='attackbox'", (ROOT / 'mate-defaults.ini').read_text())

    def test_shell_syntax(self):
        for script in [*ROOT.glob('*.sh'), *ROOT.joinpath('bin').iterdir()]:
            subprocess.run(['bash', '-n', str(script)], check=True)


class ImpacketWrapperTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('impacket_wrappers', ROOT / 'impacket_wrappers.py')
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def test_generates_py_and_non_colliding_bare_wrappers_idempotently(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            src = root / 'usr/bin'
            dst = root / 'usr/local/bin'
            src.mkdir(parents=True)
            dst.mkdir(parents=True)
            for name in ['ping', 'smbclient']:
                binary = src / name
                binary.write_text('#!/bin/sh\necho SYSTEM\n')
                binary.chmod(0o755)
            for name in ['impacket-secretsdump', 'impacket-GetNPUsers', 'impacket-ping', 'impacket-smbclient']:
                script = src / name
                script.write_text('#!/bin/sh\nprintf "%s" "$0"\nfor a in "$@"; do printf "|%s" "$a"; done\n')
                script.chmod(0o755)

            result = self.mod.install_wrappers(source_dir=src, target_dir=dst, path_dirs=(dst, src))
            self.assertEqual(
                result['created_py'],
                ['GetNPUsers.py', 'ping.py', 'secretsdump.py', 'smbclient.py'],
            )
            self.assertEqual(result['created_bare'], ['GetNPUsers', 'secretsdump'])
            self.assertEqual(result['skipped_collisions'], ['ping', 'smbclient'])
            # System binaries must never be shadowed by bare wrappers.
            self.assertFalse((dst / 'ping').exists())
            self.assertFalse((dst / 'smbclient').exists())
            # Wrapper invokes canonical /usr/bin/impacket-* path so $0 is preserved, and keeps spaced args intact.
            for cmd in ['secretsdump.py', 'secretsdump', 'ping.py']:
                out = subprocess.check_output([str(dst / cmd), 'arg with spaces', 'second'], text=True)
                expected_base = 'impacket-ping' if cmd == 'ping.py' else 'impacket-secretsdump'
                self.assertEqual(out, f'{src / expected_base}|arg with spaces|second')
            # Second run is idempotent.
            second = self.mod.install_wrappers(source_dir=src, target_dir=dst, path_dirs=(dst, src))
            self.assertEqual(second, result)

    def test_rejects_empty_source_dir(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(RuntimeError, 'No executable impacket-\\*'):
                self.mod.install_wrappers(source_dir=Path(temp), target_dir=Path(temp) / 'out', path_dirs=())


class BrowserSeedTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('browser_seed', ROOT / 'browser_seed.py')
        self.seed = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.seed)

    def _decode_varint(self, data, pos):
        value = 0
        shift = 0
        while True:
            byte = data[pos]
            pos += 1
            value |= (byte & 0x7F) << shift
            if not (byte & 0x80):
                return value, pos
            shift += 7

    def _decode_wal(self, raw):
        payload = bytearray()
        pos = 0
        while pos < len(raw):
            leftover = 32768 - (pos % 32768)
            if leftover < 7:
                pos += leftover
                continue
            crc, length, rec_type = struct.unpack_from('<IHB', raw, pos)
            pos += 7
            chunk = raw[pos:pos + length]
            pos += length
            self.assertEqual(crc, self.seed.mask_crc(self.seed.crc32c(bytes([rec_type]) + chunk)))
            payload.extend(chunk)
        return bytes(payload)

    def test_policy_embeds_burp_ca_and_rejects_invalid_der(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            subprocess.run(
                ['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                 '-keyout', str(temp / 'key.pem'), '-out', str(temp / 'ca.pem'),
                 '-days', '1', '-subj', '/CN=Test Burp CA'],
                check=True, capture_output=True,
            )
            der_path = temp / 'ca.der'
            der_bytes = ssl.PEM_cert_to_DER_cert((temp / 'ca.pem').read_text())
            der_path.write_bytes(der_bytes)
            out_path = temp / 'attackbox.json'
            self.seed.write_chromium_policy(ROOT / 'chromium-policy.json', der_path, out_path)
            rendered = json.loads(out_path.read_text())
            self.assertEqual(rendered['CACertificates'], [base64.b64encode(der_bytes).decode('ascii')])
            self.assertEqual(len(rendered['ExtensionInstallForcelist']), 3)
            self.assertEqual(
                rendered['ExtensionSettings']['gcknhkkoolaabfmlnjonogaaifnjlfnp']['toolbar_pin'],
                'default_pinned',
            )
            self.assertEqual(out_path.stat().st_mode & 0o777, 0o644)

            bad_der = temp / 'bad.der'
            bad_der.write_bytes(b'not-a-cert')
            with self.assertRaises(subprocess.CalledProcessError):
                self.seed.write_chromium_policy(ROOT / 'chromium-policy.json', bad_der, out_path)

    def test_seed_foxyproxy_writes_valid_leveldb_wal(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            store = self.seed.seed_foxyproxy(home)
            self.assertEqual((store / 'CURRENT').read_text(), 'MANIFEST-000001\n')
            self.assertTrue(self._decode_wal((store / 'MANIFEST-000001').read_bytes()))
            batch = self._decode_wal((store / '000003.log').read_bytes())
            seq, count = struct.unpack_from('<QI', batch, 0)
            self.assertEqual(seq, 1)
            self.assertEqual(count, len(self.seed.FOXYPROXY_DEFAULT_PREF))
            pos = 12
            parsed = {}
            for _ in range(count):
                self.assertEqual(batch[pos], 1)
                pos += 1
                klen, pos = self._decode_varint(batch, pos)
                key = batch[pos:pos + klen].decode('utf-8')
                pos += klen
                vlen, pos = self._decode_varint(batch, pos)
                val = json.loads(batch[pos:pos + vlen].decode('utf-8'))
                pos += vlen
                parsed[key] = val
            self.assertEqual(pos, len(batch))
            self.assertEqual(parsed, self.seed.FOXYPROXY_DEFAULT_PREF)

    def test_real_chromium_reads_and_updates_seeded_leveldb(self):
        candidates = [
            Path('/opt/ms-playwright/chromium-1255/chrome-linux64/chrome'),
        ]
        which_chromium = shutil.which('chromium')
        if which_chromium:
            candidates.append(Path(which_chromium))
        chrome = next((path for path in candidates if path.is_file() and os.access(path, os.X_OK)), None)
        if chrome is None:
            self.skipTest('No local Chromium binary available')

        burp_spec = importlib.util.spec_from_file_location('burp_ca', ROOT / 'burp_ca.py')
        burp_ca = importlib.util.module_from_spec(burp_spec)
        burp_spec.loader.exec_module(burp_ca)

        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp).resolve()
            ext = tmp / 'ext'
            ext.mkdir()
            (ext / 'manifest.json').write_text(json.dumps({
                'manifest_version': 3,
                'name': 'SeedVerify',
                'version': '1.0',
                'permissions': ['storage'],
                'options_page': 'opts.html',
            }))
            (ext / 'opts.html').write_text('<!doctype html><title>INIT</title>')
            digest = hashlib.sha256(str(ext).encode('utf-8')).hexdigest()[:32]
            ext_id = ''.join(chr(ord('a') + int(ch, 16)) for ch in digest)
            profile = tmp / 'profile'
            self.seed.write_leveldb_json_store(
                profile / 'Default/Local Extension Settings' / ext_id,
                self.seed.FOXYPROXY_DEFAULT_PREF,
            )
            process = subprocess.Popen([
                str(chrome), '--headless=new', '--no-sandbox', '--no-first-run',
                '--no-default-browser-check', '--disable-gpu', '--password-store=basic',
                '--remote-debugging-port=0', f'--user-data-dir={profile}',
                f'--disable-extensions-except={ext}', f'--load-extension={ext}',
                'about:blank',
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            try:
                deadline = time.monotonic() + 20
                port = None
                while time.monotonic() < deadline:
                    active = profile / 'DevToolsActivePort'
                    if active.exists():
                        port = int(active.read_text().splitlines()[0])
                        break
                    time.sleep(0.1)
                self.assertIsNotNone(port)
                req = urllib.request.Request(
                    f'http://127.0.0.1:{port}/json/new?chrome-extension://{ext_id}/opts.html',
                    method='PUT',
                )
                with urllib.request.urlopen(req, timeout=5) as response:
                    ws_url = json.load(response)['webSocketDebuggerUrl']
                while time.monotonic() < deadline:
                    ready = burp_ca.cdp_evaluate(
                        ws_url,
                        "typeof chrome !== 'undefined' && !!chrome.storage && !!chrome.storage.local",
                    )
                    if ready:
                        break
                    time.sleep(0.1)
                else:
                    self.fail('Timed out waiting for extension chrome.storage.local')
                result = burp_ca.cdp_evaluate(
                    ws_url,
                    '''(async () => {
                      const before = await chrome.storage.local.get(null);
                      await chrome.storage.local.set({mode: '127.0.0.1:8080'});
                      const after = await chrome.storage.local.get(null);
                      return {before, after};
                    })()''',
                )
                self.assertEqual(result['before'], self.seed.FOXYPROXY_DEFAULT_PREF)
                self.assertEqual(result['after']['mode'], '127.0.0.1:8080')
                self.assertNotIn('managed', result['after'])
            finally:
                # Chromium has renderer/extension helper processes. Waiting only
                # for the browser PID leaves writers racing TemporaryDirectory's
                # deletion of Default/ (observed Errno 39 on GitHub runners).
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)
                # A parent exit does not imply its helper processes have exited.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass


class CdpWebSocketTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('burp_ca', ROOT / 'burp_ca.py')
        self.burp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.burp)

    def _serve_once(self, response_payload):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('127.0.0.1', 0))
        server.listen(1)
        port = server.getsockname()[1]

        def handler():
            try:
                conn, _ = server.accept()
                with conn:
                    req = b''
                    while b'\r\n\r\n' not in req:
                        req += conn.recv(4096)
                    headers = dict(
                        line.split(':', 1)
                        for line in req.decode('latin-1').split('\r\n')[1:]
                        if ':' in line
                    )
                    ws_key = headers['Sec-WebSocket-Key'].strip()
                    accept = base64.b64encode(
                        hashlib.sha1((ws_key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode('ascii')).digest()
                    ).decode('ascii')
                    conn.sendall((
                        'HTTP/1.1 101 Switching Protocols\r\n'
                        'Upgrade: websocket\r\n'
                        'Connection: Upgrade\r\n'
                        f'Sec-WebSocket-Accept: {accept}\r\n\r\n'
                    ).encode('ascii'))
                    # Read masked client frame header + payload
                    b0, b1 = conn.recv(2)
                    length = b1 & 0x7F
                    if length == 126:
                        (length,) = struct.unpack('>H', conn.recv(2))
                    elif length == 127:
                        (length,) = struct.unpack('>Q', conn.recv(8))
                    mask = conn.recv(4)
                    data = bytearray()
                    while len(data) < length:
                        data.extend(conn.recv(length - len(data)))
                    # Send a ping first, verify client replies with pong, then send payload.
                    conn.sendall(bytes([0x89, 2]) + b'hi')
                    p0, p1 = conn.recv(2)
                    self.assertEqual(p0 & 0x0F, 0x0A)
                    pmask = conn.recv(4)
                    pong = bytes(b ^ pmask[i % 4] for i, b in enumerate(conn.recv(p1 & 0x7F)))
                    self.assertEqual(pong, b'hi')
                    encoded = json.dumps(response_payload).encode('utf-8')
                    if len(encoded) < 126:
                        frame = bytes([0x81, len(encoded)]) + encoded
                    else:
                        frame = bytes([0x81, 126]) + struct.pack('>H', len(encoded)) + encoded
                    conn.sendall(frame)
            finally:
                server.close()

        thread = threading.Thread(target=handler, daemon=True)
        thread.start()
        return f'ws://127.0.0.1:{port}/devtools/page/1', thread

    def test_evaluates_large_payload_and_handles_ping(self):
        big = 'x' * 300
        ws_url, thread = self._serve_once({'id': 1, 'result': {'result': {'value': big}}})
        self.assertEqual(self.burp.cdp_evaluate(ws_url, '1+1'), big)
        thread.join(timeout=5)

    def test_propagates_js_exception(self):
        ws_url, thread = self._serve_once({
            'id': 1,
            'result': {'exceptionDetails': {'text': 'ReferenceError'}},
        })
        with self.assertRaisesRegex(RuntimeError, 'ReferenceError'):
            self.burp.cdp_evaluate(ws_url, 'missing()')
        thread.join(timeout=5)


if __name__ == '__main__':
    unittest.main()

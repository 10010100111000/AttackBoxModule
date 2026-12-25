"""Render Chromium policy with Burp CA and seed user-editable FoxyProxy local storage."""
import base64
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys

FOXYPROXY_EXTENSION_ID = 'gcknhkkoolaabfmlnjonogaaifnjlfnp'
FOXYPROXY_DEFAULT_PREF = {
    'mode': 'disable',
    'sync': False,
    'autoBackup': False,
    'passthrough': '<-loopback>',
    'theme': '',
    'container': {},
    'commands': {},
    'data': [
        {
            'active': True,
            'title': 'Burp',
            'type': 'http',
            'hostname': '127.0.0.1',
            'port': '8080',
            'username': '',
            'password': '',
            'cc': '',
            'city': '',
            'color': '#ff6600',
            'pac': '',
            'pacString': '',
            'proxyDNS': True,
            'include': [],
            'exclude': [],
            'tabProxy': [],
        }
    ],
}

_WAL_BLOCK_SIZE = 32768
_WAL_HEADER_SIZE = 7
_MASK_DELTA = 0xA282EAD8


def _make_crc32c_table() -> tuple[int, ...]:
    poly = 0x82F63B78
    table = []
    for index in range(256):
        crc = index
        for _ in range(8):
            crc = (crc >> 1) ^ poly if (crc & 1) else (crc >> 1)
        table.append(crc)
    return tuple(table)


_CRC32C_TABLE = _make_crc32c_table()


def crc32c(data: bytes) -> int:
    crc = 0xFFFFFFFF
    for byte in data:
        crc = _CRC32C_TABLE[(crc ^ byte) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def mask_crc(crc: int) -> int:
    return (((crc >> 15) | (crc << 17)) + _MASK_DELTA) & 0xFFFFFFFF


def _encode_varint(value: int) -> bytes:
    if value < 0:
        raise ValueError(f'Varint must be non-negative: {value}')
    output = bytearray()
    while value >= 0x80:
        output.append((value & 0x7F) | 0x80)
        value >>= 7
    output.append(value)
    return bytes(output)


def _encode_slice(data: bytes) -> bytes:
    return _encode_varint(len(data)) + data


def _encode_wal_records(payload: bytes) -> bytes:
    output = bytearray()
    offset = 0
    block_position = 0
    first = True
    while True:
        leftover = _WAL_BLOCK_SIZE - block_position
        if leftover < _WAL_HEADER_SIZE:
            output.extend(b'\x00' * leftover)
            block_position = 0
            leftover = _WAL_BLOCK_SIZE
        available = leftover - _WAL_HEADER_SIZE
        chunk = payload[offset:offset + available]
        offset += len(chunk)
        end = offset == len(payload)
        if first and end:
            record_type = 1  # kFullType
        elif first:
            record_type = 2  # kFirstType
        elif end:
            record_type = 4  # kLastType
        else:
            record_type = 3  # kMiddleType
        checksum = mask_crc(crc32c(bytes([record_type]) + chunk))
        output.extend(struct.pack('<IHB', checksum, len(chunk), record_type))
        output.extend(chunk)
        block_position += _WAL_HEADER_SIZE + len(chunk)
        first = False
        if end:
            break
    return bytes(output)


def write_leveldb_json_store(directory: Path, items: dict[str, object]) -> Path:
    """Write a clean Chromium Local Extension Settings LevelDB containing JSON values."""
    if directory.exists():
        for child in directory.iterdir():
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
    directory.mkdir(parents=True, exist_ok=True)

    version_edit = bytearray()
    version_edit.extend(_encode_varint(1) + _encode_slice(b'leveldb.BytewiseComparator'))
    version_edit.extend(_encode_varint(2) + _encode_varint(3))  # log_number
    version_edit.extend(_encode_varint(3) + _encode_varint(4))  # next_file_number
    version_edit.extend(_encode_varint(4) + _encode_varint(len(items)))  # last_sequence

    (directory / 'MANIFEST-000001').write_bytes(_encode_wal_records(bytes(version_edit)))
    (directory / 'CURRENT').write_text('MANIFEST-000001\n', encoding='utf-8')

    batch = bytearray(struct.pack('<QI', 1, len(items)))
    for key, value in items.items():
        encoded_key = key.encode('utf-8')
        encoded_value = json.dumps(value, separators=(',', ':')).encode('utf-8')
        batch.append(1)  # kTypeValue
        batch.extend(_encode_slice(encoded_key))
        batch.extend(_encode_slice(encoded_value))
    (directory / '000003.log').write_bytes(_encode_wal_records(bytes(batch)))
    return directory


def write_chromium_policy(template_path: Path, ca_der_path: Path, output_path: Path) -> Path:
    """Embed the validated Burp DER CA into Chromium's managed CACertificates policy."""
    der_bytes = ca_der_path.read_bytes()
    subprocess.run(
        ['openssl', 'x509', '-inform', 'DER', '-noout'],
        input=der_bytes,
        check=True,
        capture_output=True,
    )
    policy = json.loads(template_path.read_text(encoding='utf-8'))
    policy['CACertificates'] = [base64.b64encode(der_bytes).decode('ascii')]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(policy, indent=2) + '\n', encoding='utf-8')
    output_path.chmod(0o644)
    return output_path


def seed_foxyproxy(home: Path, pref: dict | None = None) -> Path:
    """Pre-seed FoxyProxy's user-editable chrome.storage.local without storage.managed."""
    data = FOXYPROXY_DEFAULT_PREF if pref is None else pref
    store_dir = home / '.config/chromium/Default/Local Extension Settings' / FOXYPROXY_EXTENSION_ID
    return write_leveldb_json_store(store_dir, data)


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == 'policy':
        write_chromium_policy(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
        print('Rendered Chromium policy with Burp CACertificates:', sys.argv[4])
    elif len(sys.argv) == 3 and sys.argv[1] == 'foxyproxy':
        path = seed_foxyproxy(Path(sys.argv[2]))
        print('Seeded FoxyProxy local storage:', path)
    else:
        raise SystemExit(
            'Usage: browser_seed.py policy TEMPLATE CA_DER OUTPUT | browser_seed.py foxyproxy HOME'
        )

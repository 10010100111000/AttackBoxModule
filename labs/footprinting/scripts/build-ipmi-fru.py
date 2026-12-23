#!/usr/bin/env python3
import json
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: footprinting-build-ipmi-fru MANIFEST OUTPUT")

with open(sys.argv[1], encoding="utf-8") as stream:
    flag = json.load(stream)["flags"]["ipmi"]
output = sys.argv[2]

def field(value):
    data = value.encode("ascii")
    if len(data) > 63:
        raise SystemExit("FRU field exceeds 63 bytes")
    return bytes([0xC0 | len(data)]) + data

area = bytearray([0x01, 0x00, 0x00, 0x00, 0x00, 0x00])
for value in ("Northstar", "Edge Management Controller", "NS-BMC-01", "2.0", "NS-2026-001", flag):
    area.extend(field(value))
area.append(0xC1)
while (len(area) + 1) % 8:
    area.append(0x00)
area[1] = (len(area) + 1) // 8
area.append((-sum(area)) & 0xFF)
if sum(area) & 0xFF:
    raise SystemExit("FRU product area checksum invalid")

header = bytearray([0x01, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00])
header[7] = (-sum(header[:7])) & 0xFF
if sum(header) & 0xFF:
    raise SystemExit("FRU common header checksum invalid")

fru = bytes(header + area)
if len(fru) > 128:
    raise SystemExit("FRU data exceeds 128 bytes")
fru += b"\x00" * (128 - len(fru))
with open(output, "wb") as stream:
    stream.write(fru)
print("IPMI FRU initialized: 128 bytes")

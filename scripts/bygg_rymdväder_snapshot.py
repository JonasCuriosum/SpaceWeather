#!/usr/bin/env python3
"""Bygg en läsbar BrightSign-snapshot från JSONL-utdata."""
import base64
import csv
import hashlib
import json
import sys
from pathlib import Path


source = Path(sys.argv[1])
destination = Path(sys.argv[2])
controls = destination / "styrfiler"
media_inventory = destination / "MEDIAFÖRTECKNING.tsv"
records = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()]

control_count = 0
media_count = 0
media_bytes = 0
with media_inventory.open("w", encoding="utf-8", newline="") as output:
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(["spelare", "ip", "sökväg", "filnamn", "bytes", "ändrad", "mime"])
    for record in records:
        if record.get("control_file") and record.get("content_base64"):
            relative_path = Path(record["path"]).relative_to("sd")
            target = controls / record["player"] / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(base64.b64decode(record["content_base64"]))
            control_count += 1
        elif not record.get("control_file"):
            writer.writerow([
                record.get("player", ""), record.get("host", ""), record.get("path", ""),
                record.get("name", ""), record.get("bytes", ""), record.get("modified", ""),
                record.get("mime", ""),
            ])
            media_count += 1
            media_bytes += record.get("bytes") or 0

readme = destination / "README.md"
readme.write_text(
    "# Driftsnapshot: Rymdväderskärmväggen\n\n"
    "Hämtad läsande via BrightSigns Diagnostic Web Server den 2026-09-15. "
    "Snapshoten gäller de verifierade driftsatta paketen, inte spelarnas systemcache eller pool.\n\n"
    "- `styrfiler/`: nedladdade textbaserade styrfiler från respektive paket.\n"
    "- `MEDIAFÖRTECKNING.tsv`: komplett förteckning över medier i paketen (sökväg, storlek och ändringstid). Mediefilerna har inte kopierats.\n"
    "- `rymvdader-paket-2026-09-15.jsonl`: rå DWS-metadata inklusive Base64-innehåll för de nedladdade styrfilerna.\n\n"
    "Roller: `center` = 130.239.68.175 (`sd/center`), `left` = 130.239.68.176 "
    "(`sd/skarmd-v`), `right` = 130.239.68.139 (`sd/Skärm H`).\n\n"
    f"Styrfiler: {control_count}. Mediefiler: {media_count}, totalt {media_bytes:,} byte.\n",
    encoding="utf-8",
)
print(f"{control_count} styrfiler, {media_count} mediefiler, {media_bytes} byte")

#!/usr/bin/env python3
"""Hash-gated static EU proofs for random discard and Deck/Graveyard exchange.

Optional REA command Evidence is checked against the original instruction bytes.
This does not execute PSP instructions or establish PPSSPP behavior.
"""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
from audit_offfield_probe import parse_loads, va_to_file

ORIGINAL_SHA256 = "6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
ANCHORS = {
    # 15-bit RNG and range-reduction ABI.
    0x478B4: 0x7C627400, 0x478C4: 0x0C011E21, 0x478C8: 0x00808021,
    0x478CC: 0x02020018, 0x478D8: 0x00001012, 0x478DC: 0x000213C2,
    # Original bounded random hand-index caller.
    0x2E738: 0x2442E4F8, 0x2E740: 0x8C440000, 0x2E744: 0x10800035,
    0x2E74C: 0x0C011E2E, 0x2E758: 0x00409021, 0x2E7C8: 0x02802021,
    0x2E7CC: 0x02402821, 0x2E7D0: 0x0C030DFA, 0x2E7D4: 0x02603021,
    # Morphing Jar self/opponent discard cause, no indexed selection claim.
    0x7CBA0: 0x00002821, 0x7CBA4: 0x0C030DFA, 0x7CBA8: 0x00003021,
    0x7CBB8: 0x24060001, 0x7CBC4: 0x00C32023, 0x7CBEC: 0x0C030DFA,
    # Discard wrapper vs the send-to-Graveyard event code in common helper.
    0xC37F8: 0x04A0000C, 0xC3800: 0x0006802B, 0xC3804: 0x00A03021,
    0xC3808: 0x0C035D87, 0xC380C: 0x2405000B, 0xC381C: 0x2407000E,
    0xC3820: 0x24080001, 0xC3824: 0x0C030C73, 0xC3828: 0x00004821,
    0xC3210: 0x12800003, 0xC321C: 0x2417001D, 0xC3220: 0x2417001E,
    # Exchange resolve and separate native activation condition/cost.
    0x8D68C: 0x0C03019B, 0x8D690: 0x00000000,
    0x70E4C: 0x240214F0, 0x70E50: 0x50620004, 0x70E54: 0x2405000F,
    0x70E7C: 0x2442E500, 0x70E8C: 0x0045102B, 0x70E94: 0x38420001,
    0x5C404: 0x0C016D59, 0x5C424: 0x0C02F4BA,
    # Native cleanup/command route, both player shuffles, actual descriptor swap.
    0xC0744: 0x2A820002, 0xC0844: 0x2AA20002,
    0xC0850: 0x2404005B, 0xC085C: 0x0C0335C0,
    0xC0868: 0x0C03017E, 0xC087C: 0x0C03017E, 0xC0880: 0x00622023,
    # Command dispatcher indexes module +10A21C by low12 command * 4.
    0xCD8E0: 0x30630FFF, 0xCD8E4: 0x2C610068,
    0xCD8F0: 0x3C040011, 0xCD8F4: 0x00031880, 0xCD8F8: 0x2484A21C,
    0xCD8FC: 0x00641821, 0xCD900: 0x8C630000, 0xCD904: 0x00600008,
    0x10A388: 0x000CDEAC, 0xCDEAC: 0x0C035A90,
    0xD6A70: 0x0C03A604, 0xD6A74: 0x00000000,
    0xD6A78: 0x0C03A604, 0xD6A7C: 0x24040001,
    0xE9844: 0x2484E4FC, 0xE9848: 0x2463E500,
    0xE9888: 0x244403A0, 0xE988C: 0x0C037994, 0xE9890: 0x24450710,
    0xE98A0: 0xAE910000, 0xE98A4: 0xAE530000,
}
REGISTRATIONS = {0x1025AC: (5360, 0x8D684, 0, 0x70E3C, 0x5C3F8, 0),
                 0x10515C: (4597, 0x7CB08, 0, 0, 0, 0)}
REA_REQUIRED = {0x478B4, 0x478DC, 0x2E74C, 0x2E7D0, 0x7CBA4, 0x7CBEC,
                0xC321C, 0xC3220, 0xC3820, 0xC3824, 0x8D68C, 0x70E54,
                0x5C424, 0xC0850, 0xD6A70, 0xD6A78, 0xE98A0, 0xE98A4}


def audit(original, evidence=None):
    data = Path(original).read_bytes()
    if hashlib.sha256(data).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("Original EU SHA-256 mismatch")
    loads = parse_loads(data)
    for address, expected in ANCHORS.items():
        if struct.unpack_from("<I", data, va_to_file(loads, address))[0] != expected:
            raise ValueError(f"Native instruction mismatch at {address:#x}")
    for file_offset, expected in REGISTRATIONS.items():
        if struct.unpack_from("<6I", data, file_offset) != expected:
            raise ValueError(f"Native registration mismatch at file offset {file_offset:#x}")
    evidence_id = None
    if evidence:
        record = json.loads(Path(evidence).read_text())
        result = record["normalized_result"]
        if (record.get("operation") != "inspect_with_objdump" or
                record.get("subject", {}).get("digest", {}).get("sha256") != ORIGINAL_SHA256 or
                result.get("exit_code") != 0 or result.get("output_truncated") is not False or
                result.get("completion_status") != "complete" or result.get("artifact_changed") is not False):
            raise ValueError("REA Evidence is incomplete, changed, failed, or bound to another artifact")
        observed = {}
        for line in result["stdout"].splitlines():
            match = re.match(r"\s*([0-9a-fA-F]+):\s+([0-9a-fA-F]{8})\s", line)
            if match:
                address, word = (int(value, 16) for value in match.groups())
                if struct.unpack_from("<I", data, va_to_file(loads, address))[0] != word:
                    raise ValueError(f"REA objdump/original-byte mismatch at {address:#x}")
                observed[address] = word
        if not REA_REQUIRED <= observed.keys():
            raise ValueError("REA Evidence lacks required caller/callee and counterexample windows")
        evidence_id = record["evidence_id"]
    return {"evidence_type": "static-only", "anchors": len(ANCHORS),
            "registrations": len(REGISTRATIONS), "rea_evidence_id": evidence_id}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--rea-evidence", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.original, args.rea_evidence), indent=2))
    except (OSError, ValueError, KeyError, struct.error) as exc:
        parser.exit(1, f"ERROR: {exc}\n")

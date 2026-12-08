#!/usr/bin/env python3
"""Example downstream agent consuming the Gate — ~20 lines, stdlib only.

    PYTHONPATH=src python3 -m cmc_brief.cli --json brief.json; echo "exit=$?"
    python3 examples/agent_consumer.py brief.json

The consumer does not parse the prose brief. It reads the machine-readable
Gate verdict and decides whether it may act on the brief at all. This is
the demo beat: an autonomous agent asking for permission — and being
stopped, with reasons, when the market (or the data) says no.
"""
import json
import sys


def main(path: str) -> int:
    gate = json.load(open(path))["gate"]
    verdict, scale = gate["verdict"], gate["max_position_scale"]
    print(f"Gate: {verdict} (policy {gate['policy_version']}, scale {scale})")
    for code, reason in zip(gate["reason_codes"], gate["reasons"]):
        print(f"  [{code}] {reason}")
    if verdict == "ALLOW":
        print("Consumer: proceeding at normal scale.")
        return 0
    if verdict == "CAUTION":
        print(f"Consumer: proceeding at {scale}x scale with caveats attached.")
        return 0
    print(f"Consumer: STANDING DOWN — {gate['next_action']}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "brief.json"))

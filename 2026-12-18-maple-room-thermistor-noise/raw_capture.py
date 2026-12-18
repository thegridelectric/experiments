#!/usr/bin/env python3
"""Raw ADS1115 capture on the maple TSnap board, run on the maple pi with
the deployed scada STOPPED (one reader on the bus at a time).

For each pin, two passes: continuous conversion at 860 SPS polled as fast
as the bus allows (fast enough to resolve a 60 Hz component), then
single-shot at 8 SPS (the chip's 125 ms in-silicon integration, the spruce
reader's setting). Every read is one JSONL line
  {"t": epoch_s, "pass": "860sps"|"8sps", "pin": "P2", "term": 11, "raw": code, "v": volts}
written to --out. Nothing is averaged or filtered here; the laptop analysis
(analyze_raw.py) does the spectra.

PGA is +/-6.144 V (the TSnap divider hangs on the pi's 5 V rail, so the
scada's +/-4.096 word would clip an open thermistor). Touches only the one
ADS address given (config + conversion registers). Readback-gated: the
conversion register is trusted only after the config register reads back
the word written.

Terminal block -> chip/pin: chips [0x4B, 0x49, 0x48] are terminals 1-4,
5-8, 9-12; pin P0..P3 is (terminal-1) % 4.

Usage (scada venv has smbus2):
  ~/gridworks-scada/.venv/bin/python raw_capture.py --terminals 11,10,9 \
      --fast-seconds 30 --slow-seconds 20 --out data/raw-2026-12-18.jsonl
"""
import argparse
import json
import sys
import time

CONVERSION_REG = 0x00
CONFIG_REG = 0x01
CHIP_BY_TERMINAL_GROUP = [0x4B, 0x49, 0x48]
MUX_BY_PIN = {"P0": 0b100, "P1": 0b101, "P2": 0b110, "P3": 0b111}
PGA_6V144 = 0b000 << 9
MODE_SINGLE = 0x0100
MODE_CONTINUOUS = 0x0000
OS_START = 0x8000
COMP_DISABLE = 0b00011
DR_BITS = {8: 0b000, 16: 0b001, 32: 0b010, 64: 0b011, 128: 0b100, 250: 0b101, 475: 0b110, 860: 0b111}
LSB_VOLTS = 6.144 / 32768


def chip_and_pin(terminal: int):
    return CHIP_BY_TERMINAL_GROUP[(terminal - 1) // 4], f"P{(terminal - 1) % 4}"


def word(pin: str, sps: int, mode: int, start: bool) -> int:
    w = (MUX_BY_PIN[pin] << 12) | PGA_6V144 | mode | (DR_BITS[sps] << 5) | COMP_DISABLE
    return w | (OS_START if start else 0)


def write_config(bus, addr: int, w: int) -> None:
    bus.write_i2c_block_data(addr, CONFIG_REG, [(w >> 8) & 0xFF, w & 0xFF])
    hi, lo = bus.read_i2c_block_data(addr, CONFIG_REG, 2)
    back = ((hi << 8) | lo) & 0x7FFF  # OS bit reads back as conversion state
    if back != (w & 0x7FFF):
        raise RuntimeError(f"config readback {back:#06x} != written {w & 0x7FFF:#06x}")


def read_conversion(bus, addr: int) -> int:
    hi, lo = bus.read_i2c_block_data(addr, CONVERSION_REG, 2)
    raw = (hi << 8) | lo
    return raw - 65536 if raw & 0x8000 else raw


def capture(bus, out, addr, pin, term, sps, seconds, continuous):
    label = f"{sps}sps"
    n = 0
    if continuous:
        write_config(bus, addr, word(pin, sps, MODE_CONTINUOUS, True))
        time.sleep(2.0 / sps + 0.004)
        end = time.time() + seconds
        while time.time() < end:
            raw = read_conversion(bus, addr)
            out.write(json.dumps({"t": time.time(), "pass": label, "pin": pin, "term": term, "raw": raw, "v": round(raw * LSB_VOLTS, 6)}) + "\n")
            n += 1
    else:
        end = time.time() + seconds
        while time.time() < end:
            write_config(bus, addr, word(pin, sps, MODE_SINGLE, True))
            time.sleep(1.0 / sps + 0.004)
            raw = read_conversion(bus, addr)
            out.write(json.dumps({"t": time.time(), "pass": label, "pin": pin, "term": term, "raw": raw, "v": round(raw * LSB_VOLTS, 6)}) + "\n")
            n += 1
    out.flush()
    print(f"terminal {term} {pin} @ {addr:#04x} {label}: {n} reads in {seconds} s", file=sys.stderr)


def scan(bus) -> None:
    """Which addresses answer a one-byte read (the ADS chips should be among
    them), then each ADS chip's config register, read and written back
    unchanged. Run with the scada stopped; prints to stderr, writes nothing."""
    found = []
    for addr in range(0x08, 0x78):
        try:
            bus.read_byte(addr)
            found.append(addr)
        except OSError:
            pass
    print("answering: " + " ".join(f"{a:#04x}" for a in found), file=sys.stderr)
    for addr in CHIP_BY_TERMINAL_GROUP:
        try:
            hi, lo = bus.read_i2c_block_data(addr, CONFIG_REG, 2)
            cfg = (hi << 8) | lo
            bus.write_i2c_block_data(addr, CONFIG_REG, [hi, lo])
            print(f"ADS {addr:#04x}: config {cfg:#06x} read and written back OK", file=sys.stderr)
        except OSError as e:
            print(f"ADS {addr:#04x}: {e}", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true", help="probe the bus and the three ADS chips, capture nothing")
    ap.add_argument("--terminals", default="11,10,9")
    ap.add_argument("--fast-seconds", type=float, default=30)
    ap.add_argument("--slow-seconds", type=float, default=20)
    ap.add_argument("--bus", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    import smbus2  # on the box only
    bus = smbus2.SMBus(a.bus)
    if a.scan:
        scan(bus)
        return 0
    if not a.out:
        ap.error("--out is required unless --scan")
    terms = [int(x) for x in a.terminals.split(",")]
    with open(a.out, "a") as out:
        out.write(json.dumps({"meta": True, "t": time.time(), "terminals": terms, "fast_seconds": a.fast_seconds, "slow_seconds": a.slow_seconds, "pga_volts": 6.144}) + "\n")
        for term in terms:
            addr, pin = chip_and_pin(term)
            capture(bus, out, addr, pin, term, 860, a.fast_seconds, continuous=True)
            capture(bus, out, addr, pin, term, 8, a.slow_seconds, continuous=False)
    # leave the chip idle in single-shot mode, as the scada expects
    for term in terms:
        addr, pin = chip_and_pin(term)
        write_config(bus, addr, word(pin, 128, MODE_SINGLE, False))
    print("done ->", a.out, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

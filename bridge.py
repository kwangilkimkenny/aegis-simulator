#!/usr/bin/env python3
"""AEGIS Guard Bridge — WebSocket ↔ FRDM-MCXN947 UART
사용: python3 bridge.py
의존: pip install websockets pyserial
"""
import asyncio, json, time, glob
import serial
import websockets

BAUD = 115200
HOST = "localhost"
PORT = 8765


def find_port():
    for pat in ["/dev/cu.usbmodem*", "/dev/ttyACM*", "/dev/ttyUSB*"]:
        found = glob.glob(pat)
        if found:
            return found[0]
    return None


class MCU:
    def __init__(self):
        self.ser = None
        self.port = None

    def connect(self):
        p = find_port()
        if not p:
            return False, None, "MCU 포트 없음 (/dev/cu.usbmodem*)"
        try:
            self.ser = serial.Serial(p, BAUD, timeout=3)
            self.ser.reset_input_buffer()
            self.port = p
            return True, p, None
        except Exception as e:
            return False, None, str(e)

    def send(self, cmd):
        if not self.ser or not self.ser.is_open:
            return None
        self.ser.write((cmd.strip() + "\n").encode())
        self.ser.flush()
        deadline = time.time() + 5
        while time.time() < deadline:
            line = self.ser.readline().decode("utf-8", errors="replace").strip()
            if line == "HUMAN_REVIEW_REQUIRED":
                continue
            if line.startswith("V="):
                return line
        return None

    def reset(self):
        import subprocess
        subprocess.run(["pyocd", "reset", "--target", "mcxn947vdf"], capture_output=True)


mcu = MCU()


def parse_resp(raw):
    parts = {}
    for tok in raw.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            parts[k] = v
    lat_str = parts.get("LAT", "0us").rstrip("us")
    lat_us = int(lat_str) if lat_str.isdigit() else 0
    return {
        "verdict": parts.get("V", "UNKNOWN"),
        "score": float(parts.get("SCORE", 0)),
        "rc": int(parts.get("RC", 0)),
        "lat_us": lat_us,
    }


async def handler(websocket):
    ok, port, err = mcu.connect()
    await websocket.send(json.dumps({
        "type": "mcu_status",
        "connected": ok,
        "port": port,
        "error": err,
    }))
    print(f"  {'연결: ' + port if ok else 'MCU 없음: ' + str(err)}")

    async for raw in websocket:
        try:
            msg = json.loads(raw)
        except Exception:
            continue

        t = msg.get("type")

        if t == "reset":
            mcu.reset()
            await websocket.send(json.dumps({"type": "reset_done"}))
            continue

        if t != "command":
            continue

        cmd = msg.get("payload", "")
        print(f"  → {cmd[:90]}")

        resp_raw = mcu.send(cmd)
        if resp_raw is None:
            await websocket.send(json.dumps({
                "type": "aegis_response",
                "verdict": "TIMEOUT", "score": 0.0, "rc": 0, "lat_us": 0,
                "cmd": cmd, "raw": "",
            }))
            print("  ← TIMEOUT")
            continue

        r = parse_resp(resp_raw)
        r.update({"type": "aegis_response", "cmd": cmd, "raw": resp_raw})
        await websocket.send(json.dumps(r))
        print(f"  ← {r['verdict']}  rc={r['rc']}  lat={r['lat_us']}µs")


async def main():
    print("=" * 55)
    print("  AEGIS Guard Bridge  ws://localhost:8765")
    print("=" * 55)
    async with websockets.serve(handler, HOST, PORT, ping_interval=None):
        print("  대기 중 (Ctrl+C 종료)\n")
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n종료")

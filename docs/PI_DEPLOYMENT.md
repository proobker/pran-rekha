# Pran Rekha — Pi deployment, demo logins & wiring

Single reference for the live demo and its Raspberry Pi 3 B+ RFID reader: the public
URL, the demo account credentials, the Arduino Uno + RC522 + LCD wiring, and the
scanner service on the Pi. **Synthetic demo data only — not a clinical system.**

> ⚠️ These are well-known demo passwords on a public URL. Fine for a demo; never
> put real patient data behind them.

## Live URL

- Web portal: **https://pranrekha.rabidahal.com.np** (opens on `/patient`)
- Portals by path: `/patient`, `/paramedic`, `/lab`, `/hospital`

## Demo logins

Password pattern for the portal accounts is `pran-demo-<username>`.

| Portal (URL)            | Username         | Password                | Role / notes                          |
| ----------------------- | ---------------- | ----------------------- | ------------------------------------- |
| Patient (`/patient`)    | `siddharth`      | `pran-demo-siddharth`   | patient — owns demo profile PR-9042-8819 |
| Patient (`/patient`)    | `maya.patient`   | `pran-demo-patient`     | patient                               |
| Paramedic (`/paramedic`)| `paramedic`      | `pran-demo-paramedic`   | field/paramedic — bound to reader-pi-uno |
| Lab (`/lab`)            | `lab`            | `pran-demo-lab`         | lab clinician                         |
| Hospital (`/hospital`)  | `hospital`       | `pran-demo-hospital`    | hospital clinician                    |
| Hospital (`/hospital`)  | `approver`       | `pran-demo-approver`    | hospital clinician (approver)         |
| Hospital (`/hospital`)  | `demo.clinician` | `pran-demo-clinician`   | clinician                             |
| Admin (API only)        | `admin`          | `pran-demo-admin`       | admin — no dedicated page             |

The 7-card demo batch (`demo-rfid-<uid>`) uses passwords generated at enrollment
time into an ignored `.data/<batch>-credentials.json`; not fixed in code.

## Hardware wiring (Arduino Uno R3)

Power off before changing wires. **RC522 is 3.3 V, never 5 V.**

### RC522 RFID reader → Uno (SPI)

| RC522    | Uno Pin | Notes                          |
| -------- | ------- | ------------------------------ |
| 3.3V     | 3.3V    | ⚠️ not 5V                       |
| GND      | GND     |                                |
| SDA / SS | D10     | SPI chip-select (not I²C SDA)  |
| SCK      | D13     |                                |
| MOSI     | D11     |                                |
| MISO     | D12     |                                |
| RST      | D9      |                                |
| IRQ      | —       | unconnected                    |

Code: `MFRC522 reader(10, 9);` → SS=10, RST=9. Use a 5 V→3.3 V level translator on
the Uno output signals to the RC522 (SS, SCK, MOSI, RST).

### 16×2 I²C LCD → Uno

| LCD | Uno Pin | Notes                                 |
| --- | ------- | ------------------------------------- |
| VCC | 5V      |                                       |
| GND | GND     | a flaky ground causes movement-garbage |
| SDA | A4      | I²C data                              |
| SCL | A5      | I²C clock                             |

I²C address auto-detected at **0x27** or **0x3F**. If the display shows random
symbols, it's usually the contrast trimmer or a loose SDA/SCL/GND wire.

### Healthy status line

```
Arduino STATUS   RFID=OK   VERSION=92   LCD=0x27
```

- `RFID=MISSING` / `VERSION=00` or `FF` → RC522 power or SPI wiring.
- `LCD=MISSING` → LCD not answering on I²C (check SDA/A4, SCL/A5, VCC, GND).
- Firmware re-probes and re-inits the LCD every ~10 s, so a reconnected or
  glitched LCD recovers on its own within ~10 s (no reset needed).

## Architecture

The web app and API run on Render (see the readme's Deployment section), with
data in Turso. The Pi runs only the scanner bridge; no laptop is needed at runtime.

```
RFID card → Uno → USB serial → Pi bridge (scanner.py) → HTTPS → Render API
Browser → https://pranrekha.rabidahal.com.np (Render) → Next.js → /api → API
```

## Pi service (systemd --user, lingering enabled → auto-start on boot)

| Service                     | Purpose                                                     |
| --------------------------- | ----------------------------------------------------------- |
| `patient-scanner.service`   | Arduino serial bridge (`scanner.py`), `API_ORIGIN` = Render URL |

Install or reinstall it from Windows with `.\scripts\start-scanner.ps1` (defaults
to the Render URL; see `docs/RFID_UNO.md`). Its credential lives in
`~/patient-scanner/scanner.env` on the Pi (mode 600).

Common commands (run on the Pi as `scanner`):

```bash
systemctl --user restart patient-scanner.service
systemctl --user status patient-scanner.service -l | grep STATUS   # Arduino health
journalctl --user -u patient-scanner.service -n 30 --no-pager
```

## Rebuilding after code changes

- **Web/API:** push to `main`; Render rebuilds the Docker image and redeploys.
- **Pi bridge:** rerun `.\scripts\start-scanner.ps1`, which copies the current
  `firmware/pi_bridge/scanner.py` and service file to the Pi and restarts it.
- **Firmware:** stop the bridge, `arduino-cli compile` + `upload` from
  `~/patient-scanner`, restart the bridge.

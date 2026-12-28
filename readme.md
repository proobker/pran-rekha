# Pran Rekha

Pran Rekha is a source-linked patient-record prototype for the Ullens Hackathon. Patients choose which signed entries may be shared in an emergency; paramedics find the record by RFID card or QR locator and get a short-lived, audited view of only that approved scope; hospitals receive pre-arrival alerts; labs sign new entries.

The prototype is not a clinical system. It does not diagnose, recommend treatment, confirm current medication use, or contain real patient data.

The server seeds published demo accounts and synthetic records outside production. In production (`NODE_ENV=production`), it skips all fixture seeding, leaves login fields blank, and refuses to start with a database containing the built-in demo accounts or Siddharth demo profile, unless `DEMO_MODE=true` is set (as the public synthetic demo on Render does). Use a clean database for any real production.

For a full plain-language tour of the code, see [CODEBASE_EXPLAINED.md](CODEBASE_EXPLAINED.md).

## Requirements

- Node.js 24 or newer
- npm 11 or newer

Storage goes through `@libsql/client`: a local SQLite file by default, or a Turso database when `TURSO_DATABASE_URL` is set.

## Run the demo

```powershell
rtk npm install
rtk npm run dev
```

Open `http://localhost:5173`. The API (port 4100) creates `.data/pran-rekha-demo.sqlite` and the demo accounts on first start. Each portal pre-fills its own demo login:

| Portal | Username | Password |
|---|---|---|
| Patient (`/patient`) | `siddharth` | `pran-demo-siddharth` |
| Paramedic (`/paramedic`) | `paramedic` | `pran-demo-paramedic` |
| Hospital (`/hospital`) | `hospital` | `pran-demo-hospital` |
| Lab (`/lab`) | `lab` | `pran-demo-lab` |
| Break-glass approver (`/hospital`) | `approver` | `pran-demo-approver` |
| Admin (API only: readers, tags) | `admin` | `pran-demo-admin` |

Useful database commands:

- `rtk npm run demo:seed` wipes the demo database back to its fixtures. Restart the API afterwards; it re-creates the portal accounts and Siddharth's record on start.
- `rtk npm run demo:reset` deletes only `.data/pran-rekha-demo.sqlite` and its SQLite sidecars, and refuses to run unless `demo:seed` has written the synthetic-workspace marker.

Environment variables (`DATABASE_PATH`, `TURSO_DATABASE_URL`, `TURSO_AUTH_TOKEN`, `API_PORT`, `PORT`, `PUBLIC_ORIGIN`, `DEMO_MODE`, `NEXT_PUBLIC_DEMO_MODE`) are explained in `.env.example`; nothing loads that file automatically.

## Deployment (Render)

The public demo runs at https://pranrekha.rabidahal.com.np on Render, defined by `render.yaml`. Render builds the root `Dockerfile` (Node 24, `npm ci`, `npm run build`) and runs `npm start`, which starts the API on `127.0.0.1:4100` and Next.js on Render's `PORT`; Next.js proxies `/api/*` to the API. Data lives in Turso: set `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` as secrets in the Render dashboard. Without them the container falls back to an ephemeral SQLite file that resets on every deploy. The health check is `GET /api/health`.

Render's free plan sleeps the service after about 15 minutes without traffic, and the next visit takes 30–60 seconds to load. A cron-job.org job requests `https://pran-rekha.onrender.com/api/health` every 10 minutes from 6am to 4pm Nepal time, Monday to Friday (`*/10 6-15 * * 1-5`, time zone `Asia/Kathmandu`). It does not run 24/7 because each Render workspace gets 750 free instance-hours a month and one always-on service uses up to 744. `.github/workflows/keep-alive.yml` did this before and is now disabled on GitHub: its 10-minute schedule really ran hours apart. Leave it off, or it also wakes the app outside those hours.

The Raspberry Pi RFID reader posts scans straight to the Render URL over HTTPS; see `docs/PI_DEPLOYMENT.md`.

## Install on a phone (PWA)

The web app is installable: a manifest, icons, and the service worker turn it into a full-screen home-screen app. Phones require HTTPS for camera access, service worker registration, and installation. When hosted on Render, the website is served securely over HTTPS by default.

Open your hosted Render URL (or port forward `5173 -> localhost:5173` via USB debugging in Chrome for local development), log in, and use **Install app** (Android Chrome) or **Share → Add to Home Screen** (iOS Safari).

For a USB-connected Android phone, `chrome://inspect` → Port forwarding `5173 → localhost:5173` also works, because `localhost` counts as secure. `npm run dev:https --workspace @pran-rekha/web` serves a self-signed certificate on the LAN, but phones won't trust it, so the camera works only after accepting the warning and the service worker won't register.

To change the branding, replace `apps/web/assets/logo-wordmark.png` (header and offline page) and `apps/web/assets/icon.png` (the square-ish mark used for app icons and favicon, currently the heartbeat cropped from the wordmark), then run `rtk npm run icons --workspace @pran-rekha/web`.

## Verification

```powershell
rtk npm run typecheck
rtk npm run test
rtk npm run build
rtk npm run test:e2e
```

`test:e2e` runs Playwright against the production build (`npm run build` first) in headless Microsoft Edge, using a throwaway `.data/e2e.sqlite`. Stop `npm run dev` before running it.

## Workspace map

- `apps/web`: Next.js patient, paramedic, hospital and lab portals (PWA)
- `server`: Express API, session boundary, libSQL/SQLite storage, and seed/reset scripts
- `packages/contracts`: shared Zod schemas and wire types
- `packages/domain`: pure medication lifecycle rules
- `scripts`: RFID simulator, demo card capture/enrollment, and Pi scanner provisioning (`start-scanner.ps1`)
- `firmware`: ESP32 and Arduino Uno + Raspberry Pi RFID readers
- `tests`: unit, API and browser checks
- `presentation`: hackathon slide deck (`node presentation/serve.mjs`) and demo videos
- `Dockerfile`, `render.yaml`: Render deployment

## Documentation

| Document | What it covers |
|---|---|
| [CODEBASE_EXPLAINED.md](CODEBASE_EXPLAINED.md) | Plain-language tour of every part of the code |
| [pitch.md](pitch.md) | Hackathon pitch |
| [docs/PI_DEPLOYMENT.md](docs/PI_DEPLOYMENT.md) | Live URL, demo logins, Uno wiring, Pi scanner service |
| [docs/RFID_UNO.md](docs/RFID_UNO.md) | Arduino Uno + Pi bridge setup, provisioning, demo card enrollment |
| [docs/RFID.md](docs/RFID.md) | ESP32 Wi-Fi reader |
| [docs/DEVICE_MATRIX.md](docs/DEVICE_MATRIX.md) | Dated hardware verification record |
| [docs/PRODUCT_SAFETY_PLAN.md](docs/PRODUCT_SAFETY_PLAN.md) | Safety measures in the demo and what a pilot would still need |
| [docs/NEPAL_LAB_REPORT_INGESTION_RESEARCH.md](docs/NEPAL_LAB_REPORT_INGESTION_RESEARCH.md) | Research on ingesting Nepali lab reports |
| [docs/ASSET_LICENSES.md](docs/ASSET_LICENSES.md) | Licences and hashes of bundled models and OCR files |

## Boundaries

Synthetic demo data only; no clinical review. The public deployment is a demo with published passwords; never put real patient data in it. Face lookup is candidate-only and never unlocks a record. Face photos and descriptors saved at hospital registration are stored in the demo database, served only to hospital staff, deleted after 30 days, and deletable by the patient. The Nepali interface text is a draft pending native-speaker review; no native-script product name has been asserted.

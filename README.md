# SunShield Week-1 Capture App

The phone-side half of the week-1 repeatability study (protocol: `../sunshield-week1-protocol.md`). Built 4 Dec 2026, ahead of team formation, so the study can start the day teammates say yes.

## What it does

`index.html` — a single-page phone web app:

1. **Guided capture** — front camera with face oval; MediaPipe FaceMesh places three skin ROIs (forehead, both cheeks); median colour per ROI, specular highlights dropped.
2. **Grey-reference calibration** — hold a matte grey card (or grey/white paper) in the yellow box; per-photo linear-RGB gains correct the illuminant cast, exactly as `sunshield/ita.py` does.
3. **Lighting checks** — warns on too-dark, blown-out, or strong side-shadow captures before they pollute the dataset.
4. **5 repeats, one session** — countdown per capture; ITA computed on-device with colour math verified identical to the Python implementation (sRGB → XYZ D65 → CIELAB → ITA).
5. **Export** — session JSON download + WhatsApp-ready summary copy. Photos never leave the phone; only numbers export.
6. **Fallbacks** — manual tap-three-points mode if FaceMesh fails to load; demo mode (synthetic data, clearly flagged) to test the flow without a camera.

`load_study.py` — merges session JSONs and runs the pre-registered gate via `sunshield.repeatability.analyse`:

```bash
python3 load_study.py S01.json S02.json S03.json ...
python3 load_study.py --demo        # synthetic smoke test
```

Demo-flagged sessions are refused unless `--allow-demo` is passed, so synthetic data can never enter the real verdict.

## Running it

Open `index.html` on a phone browser (needs HTTPS or localhost for camera access — serve the folder with any static host, or `python3 -m http.server` on a laptop and open via LAN with a tunnel; simplest: deploy the single file to any free static host the team controls). FaceMesh loads from CDN on first open (needs internet once).

## Study flow (week 1, 9–15 Dec)

1. Each subject runs one session (5 captures) following the on-screen checklist.
2. Subjects send their JSON to the team lead.
3. Lead runs `load_study.py` → pooled σ_w, ICC, per-band fairness table, PASS/FAIL verdict.
4. PASS → measurement claims unlocked for the deck (with SDC error bars). FAIL → pivot to the environment-only adherence coach, per protocol.

## Verification (4 Dec 2026)

- JS ITA math vs Python `ita.py`: identical to 4 decimal places on 5 test colours, raw and grey-calibrated.
- End-to-end: 6 synthetic sessions generated through the app's math → `load_study.py` merged → gate verdict computed (σ_w 1.29°, ICC 0.999, PASS on synthetic data — pipeline check only, not evidence).
- Demo-session refusal verified.

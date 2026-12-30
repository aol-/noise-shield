# Noise Shield (`noise-shield`)

**Real-time Web Audio acoustic ANC headphone masker & leaf-blower blocker — zero dependencies, stereo uncorrelated synthesis, 8-band masking EQ, real-time peak/RMS ear-safety limiter guard, portable JSON preset export/import, optional local room spectrum matcher, and companion headless Linux PipeWire/ffplay CLI.**

Live web app: **https://yuup.com/noise-shield/**

---

## Why Noise Shield?

Active noise-canceling (ANC) headphones attenuate steady low-frequency rumble, but **two-stroke gas leaf blowers** constantly rev their throttle up and down across **80–600 Hz**, outpacing ANC feedback loops and repeatedly resetting the brain's orienting reflex. Pure white noise sounds hissy and leaves low-mid rumble poking straight through.

`Noise Shield` layers calibrated **uncorrelated stereo Sub-Rumble, Brown (`-6 dB/oct`), Pink (`-3 dB/oct`), and Soft White** noise plus **100% procedural Storm Rain, Box Fan, and Wind Swell** textures through an **8-band real-time acoustic masking sculptor** directly targeting the leaf-blower frequency bands—so you can keep windows cracked for healthy ventilation (clearing indoor CO₂ and gas-stove emissions) while protecting your focus.

---

## Key Features

- **Zero-Dependency Single-File Web App (`index.html`):** Works offline or live at `https://yuup.com/noise-shield/` on Linux, macOS, Windows, iOS, and Android. Zero external audio files, zero CDN scripts, zero tracking.
- **Real-Time Peak & RMS Ear-Safety Limiter Guard (Web UI & CLI):** Post-master brickwall peak limiter (`-6` / `-3` / `-1` dBTP) + 2x oversampled soft-clip ceiling + sustained RMS auto-governor (`-16` / `-12` / `-9` dBFS) with live Peak, RMS, and Gain Reduction (`GR`) metering in `index.html`, mirrored by `acompressor` + `alimiter(level=false)` in the headless `noise-shield` CLI.
- **Portable JSON EQ & Preset Export/Import (`noise-shield-preset/v1`):** Export any custom layer mix, 8-band EQ curve, and safety ceiling from `index.html` or `noise-shield export`, and load it straight back into the Web UI or headless PipeWire CLI (`noise-shield import` / `noise-shield play --preset-file`).
- **Seamless Uncorrelated Stereo Synthesis:** Equal-power crossfaded 12–14s dual-channel buffers with a constant-power Mid/Side **Stereo Cocoon** width matrix (`0%` Mono → `100%` Wide) so long headphone sessions never feel claustrophobic.
- **8-Band Real-Time Biquad Sculptor (`63 Hz – 8 kHz`):** Dedicated amber-highlighted **Leaf Blower Zone (`125 / 250 / 500 Hz`)** and live logarithmic FFT spectrum + analytical EQ response curve.
- **Optional Local Room Sniffer (100% In-Browser Mic FFT):** Opt-in live microphone overlay detects your actual outdoor nuisance peak in Hz and offers one-click **Match EQ to Room** (never recorded or uploaded).
- **Headphone & Lock-Screen Media Controls:** Synced silent keepalive audio + Media Session API (`play`/`pause`/`stop`) for iOS background playback, Android lock screen, GNOME/MPRIS, and hardware headphone buttons.

---

## Quick Start

### 1. Use Online Immediately
Open **https://yuup.com/noise-shield/** on desktop or phone, put on your ANC headphones, and press **Engage Shield** (or `Space`).

### 2. Install Local CLI & Offline Web Studio (Linux)
```bash
curl -LO https://github.com/aol-/noise-shield/releases/latest/download/noise-shield-v1.1.0.tar.gz
tar -xzf noise-shield-v1.1.0.tar.gz
cd noise-shield
./install.sh
```

### 3. CLI Usage
```bash
# Serve and open the interactive Web Audio UI locally
noise-shield web

# Run headless stereo Leaf Blower Shield with strict ear-safety ceiling (-6 dBTP / -16 dBFS RMS)
noise-shield play --preset blower --vol 0.22 --limit-db -6 --rms-ceiling -16

# Export a custom 8-band EQ preset to JSON (compatible with index.html Import JSON)
noise-shield export --preset blower --eq "3,6,7,5,1,-2,-4,-8" --out window-guard.json

# Validate & import a JSON preset exported from index.html, then play it headlessly
noise-shield import window-guard.json --save-name window-guard
noise-shield play --preset-file window-guard.json --dry-run --json

# List built-in and imported presets
noise-shield presets
```

---

## Testing

```bash
python3 -m unittest discover -s tests -v
```

---

## Keyboard Shortcuts (Web UI)

| Key | Action |
|---|---|
| `Space` | Engage / Pause Shield (with smooth click-free fade) |
| `M` | Mute / Unmute |
| `↑` / `↓` | Master Volume ±5% |
| `1` – `8` | Switch presets |
| Double-click EQ slider | Reset band to `0 dB` |

---

## License

Licensed under **GPL-3.0-or-later**. See [`LICENSE`](LICENSE).

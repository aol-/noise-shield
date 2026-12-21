# Noise Shield (`noise-shield`)

**Real-time Web Audio acoustic ANC headphone masker & leaf-blower blocker — zero dependencies, stereo uncorrelated synthesis, 8-band masking EQ, optional local room spectrum matcher, and companion headless Linux PipeWire/ffplay CLI.**

Live web app: **https://yuup.com/noise-shield/**

---

## Why Noise Shield?

Active noise-canceling (ANC) headphones attenuate steady low-frequency rumble, but **two-stroke gas leaf blowers** constantly rev their throttle up and down across **80–600 Hz**, outpacing ANC feedback loops and repeatedly resetting the brain's orienting reflex. Pure white noise sounds hissy and leaves low-mid rumble poking straight through.

`Noise Shield` layers calibrated **uncorrelated stereo Sub-Rumble, Brown (`-6 dB/oct`), Pink (`-3 dB/oct`), and Soft White** noise plus **100% procedural Storm Rain, Box Fan, and Wind Swell** textures through an **8-band real-time acoustic masking sculptor** directly targeting the leaf-blower frequency bands—so you can keep windows cracked for healthy ventilation (clearing indoor $CO_2$ and gas-stove emissions) while protecting your focus.

---

## Key Features

- **Zero-Dependency Single-File Web App (`index.html`):** Works offline or live at `https://yuup.com/noise-shield/` on Linux, macOS, Windows, iOS, and Android. Zero external audio files, zero CDN scripts, zero tracking.
- **Seamless Uncorrelated Stereo Synthesis:** Equal-power crossfaded 12–14s dual-channel buffers with a constant-power Mid/Side **Stereo Cocoon** width matrix (`0%` Mono → `100%` Wide) so long headphone sessions never feel claustrophobic.
- **8-Band Real-Time Biquad Sculptor (`63 Hz – 8 kHz`):** Dedicated amber-highlighted **Leaf Blower Zone (`125 / 250 / 500 Hz`)**, live logarithmic FFT spectrum + analytical EQ response curve, and ear-safe mastering (`24 Hz` subsonic DC guard + soft `DynamicsCompressorNode` ceiling).
- **Optional Local Room Sniffer (100% In-Browser Mic FFT):** Opt-in live microphone overlay detects your actual outdoor nuisance peak in Hz and offers one-click **Match EQ to Room** (never recorded or uploaded).
- **Headphone & Lock-Screen Media Controls:** Synced silent keepalive audio + Media Session API (`play`/`pause`/`stop`) for iOS background playback, Android lock screen, GNOME/MPRIS, and hardware headphone buttons.
- **8 One-Click Presets + Shareable URL Hash + Local Saved Mixes:** Includes *Leaf Blower Shield*, *2-Stroke / Mower*, *Rain Over Blower*, *Jet Cabin ANC+*, *Pure Brown*, *Pure Pink*, *Soft White*, and *Voice & Office*.
- **Companion Headless Linux CLI (`noise-shield`):** Serve the web app locally or stream calibrated stereo masking audio straight into PipeWire/PulseAudio via `ffplay` alongside Spotify, YouTube, or calls.

---

## Quick Start

### 1. Use Online Immediately
Open **https://yuup.com/noise-shield/** on desktop or phone, put on your ANC headphones, and press **Engage Shield** (or `Space`).

### 2. Install Local CLI & Offline Web Studio (Linux)
```bash
curl -LO https://github.com/aol-/noise-shield/releases/latest/download/noise-shield-v1.0.0.tar.gz
tar -xzf noise-shield-v1.0.0.tar.gz
cd noise-shield
./install.sh
```

### 3. CLI Usage
```bash
# Serve and open the interactive Web Audio UI locally
noise-shield web

# Run headless stereo Leaf Blower Shield via PipeWire / ffplay (mixes cleanly with other apps)
noise-shield play --preset blower --vol 0.22

# Run for 1 hour with extra-dark 2-stroke mower masking
noise-shield play --preset mower --vol 0.25 --duration 3600

# List all presets
noise-shield presets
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

#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
SHARE_DIR="$HOME/.local/share/noise-shield"
APP_DIR="$HOME/.local/share/applications"

mkdir -p "$BIN_DIR" "$SHARE_DIR" "$APP_DIR"

install -m 0755 "$SCRIPT_DIR/noise-shield" "$BIN_DIR/noise-shield"
install -m 0644 "$SCRIPT_DIR/index.html" "$SHARE_DIR/index.html"

cat > "$APP_DIR/noise-shield.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Noise Shield
Comment=Acoustic ANC Headphone Masker & Leaf Blower Blocker
Exec=$BIN_DIR/noise-shield web
Icon=audio-headphones
Terminal=false
Categories=AudioVideo;Audio;Utility;
EOF

echo "Installed Noise Shield:"
echo "  CLI:     $BIN_DIR/noise-shield"
echo "  Web UI:  $SHARE_DIR/index.html"
echo "  Desktop: $APP_DIR/noise-shield.desktop"
echo ""
echo "Quick start:"
echo "  noise-shield web                     # Open local Web Audio studio"
echo "  noise-shield play --preset blower    # Headless stereo masking via PipeWire/ffplay"

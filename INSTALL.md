# MediaForge - Installation & Distribution Guide

## 🚀 Quick Start for Users (No Installation Needed!)

### Option 1: Use Pre-built App (Recommended)

1. **Download** `MediaForge.app.zip` from the releases page
2. **Extract** the zip file
3. **Drag** `MediaForge.app` to your Applications folder
4. **First Launch**: Right-click → Open (to bypass Gatekeeper)
5. **Done!** Start creating videos

### Option 2: Run from Source

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/MediaForge.git
cd MediaForge

# Install dependencies
python3 -m pip install -r requirements.txt

# Run the app
python3 mediaforge.py
```

---

## 🔧 For Developers

### Prerequisites

- macOS 12.0 or higher
- Python 3.8+
- FFmpeg (install via Homebrew: `brew install ffmpeg`)

### Build from Source

```bash
# 1. Clone and enter directory
git clone https://github.com/YOUR_USERNAME/MediaForge.git
cd MediaForge

# 2. Install dependencies
python3 -m pip install -r requirements.txt

# 3. (Optional) Setup FFmpeg binaries in assets/
./setup_ffmpeg_assets.sh

# 4. Build standalone app
python3 -m PyInstaller MediaForge.spec

# 5. App will be in dist/MediaForge.app
open dist/
```

### Development Mode

```bash
# Run directly for development
python3 mediaforge.py
```

---

## 📦 Distribution Guide (For Team Sharing)

### Method 1: Simple Zip File (Easiest)

```bash
# After building the app:
cd dist
zip -r MediaForge.app.zip MediaForge.app

# Share MediaForge.app.zip via:
# - Email
# - Dropbox/Google Drive
# - Internal file share
# - Slack/Teams
```

**Users just need to**:
1. Download and extract
2. Move to Applications
3. Right-click → Open first time

### Method 2: Create DMG Installer (Professional)

```bash
# Install create-dmg
brew install create-dmg

# Create DMG
create-dmg \
  --volname "MediaForge" \
  --volicon "icon.icns" \
  --window-pos 200 120 \
  --window-size 600 400 \
  --icon-size 100 \
  --icon "MediaForge.app" 175 120 \
  --hide-extension "MediaForge.app" \
  --app-drop-link 425 120 \
  "MediaForge-Installer.dmg" \
  "dist/MediaForge.app"
```

**Users just need to**:
1. Download DMG
2. Open DMG
3. Drag MediaForge to Applications
4. Done!

### Method 3: Internal Server (For Companies)

```bash
# Host on internal web server
scp MediaForge.app.zip user@internal-server:/var/www/downloads/

# Or use company file sharing:
# - SharePoint
# - Internal wiki
# - Confluence
```

---

## 🔐 macOS Gatekeeper Bypass

Since the app isn't signed with an Apple Developer certificate, users will see a warning on first launch.

### For End Users:

**First Launch**:
1. Right-click (or Control-click) MediaForge.app
2. Click "Open"
3. Click "Open" in the dialog
4. App will open and remember this setting

**Alternative** (if right-click doesn't work):
```bash
xattr -cr /Applications/MediaForge.app
```

### For IT Admins (Company Deployment):

```bash
# Remove quarantine attribute before distribution
xattr -dr com.apple.quarantine MediaForge.app

# Or create a post-install script
#!/bin/bash
xattr -cr /Applications/MediaForge.app
```

---

## 🆘 Troubleshooting

### "App is damaged and can't be opened"

**Solution**:
```bash
xattr -cr /Applications/MediaForge.app
```

### "FFmpeg not found"

**Solution**:
```bash
# Install FFmpeg
brew install ffmpeg

# Or download standalone FFmpeg and place in assets/bin/
```

### App won't launch

**Check**:
1. macOS version (need 12.0+)
2. Architecture (need Apple Silicon or Intel)
3. Permissions (app needs read/write access)

**Debug mode**:
```bash
# Run from terminal to see errors
/Applications/MediaForge.app/Contents/MacOS/MediaForge
```

---

## 📊 File Sizes

- **MediaForge.app**: ~150MB (standalone)
- **Zipped**: ~80MB (for sharing)
- **DMG**: ~85MB (installer)

---

## 🔄 Updating

### For Users:
1. Download new version
2. Drag to Applications (replace old)
3. Done!

### For Developers:
```bash
git pull
python3 -m pip install -r requirements.txt --upgrade
python3 -m PyInstaller MediaForge.spec --clean
```

---

## 💡 Tips

### For Fast Distribution:
- Use zip file (smallest, fastest)
- Host on Dropbox/Google Drive
- Share direct download link

### For Professional Look:
- Use DMG installer
- Add custom background image
- Include README in DMG

### For Company Deployment:
- Pre-remove quarantine attribute
- Include in software portal
- Add to MDM (Jamf, Intune)

---

## 📞 Support

- **User Guide**: See `USER_GUIDE.md`
- **Technical Docs**: See `README.md`
- **Issues**: GitHub Issues
- **Internal Support**: Contact IT or dev team

---

**Happy video creating! 🎬✨**

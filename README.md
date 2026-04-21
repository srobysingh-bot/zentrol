# Zentrol

**Universal Remote System for Home Assistant**

A production-grade Home Assistant integration that provides a universal remote system for TVs, AVRs, media players, and more — with a realistic Firemote-style UI and zero YAML configuration.

---

## ✨ Features

- 🎮 **Universal Remote** — One integration for all your devices
- 🖥️ **Firemote-style UI** — Realistic remote card with D-pad, media controls, app launchers
- 🔧 **Zero YAML** — Fully UI-driven setup via Config Flow
- 📱 **4 Layouts** — Fire TV, Standard TV, AVR, Simple
- 🎨 **Dark & Light Themes** — Glassmorphism design with customizable styling
- 🔘 **Custom Buttons** — Add your own buttons with any command
- 📺 **App Launchers** — Netflix, YouTube, Disney+, Spotify, Plex, Kodi
- 🔄 **Button Overrides** — Override any button with custom service calls
- ⚡ **6 Device Adapters** — Fire TV, Android TV, LG webOS, Samsung TV, Denon AVR, Generic

---

## 📦 Installation (HACS)

1. Open **HACS** in Home Assistant
2. Click **⋮** → **Custom repositories**
3. Add: `https://github.com/srobysingh-bot/zentrol`
4. Category: **Integration**
5. Click **Install**
6. **Restart Home Assistant**
7. Go to **Settings → Devices & Services → + Add Integration → Zentrol**

That's it. No manual file copying. No YAML editing.

---

## 🚀 Quick Start

After installing via HACS:

1. **Add Integration** → Select device type (Fire TV, LG, Samsung, AVR, Generic...)
2. Enter device details (entity ID or host)
3. Add the Lovelace card:

```yaml
type: custom:zentrol-card
entity: remote.zentrol_living_room
layout: firetv
style:
  theme: dark
```

---

## 🎮 Supported Devices

| Device | Adapter | Connection |
|--------|---------|------------|
| Amazon Fire TV | `firetv` | ADB via HA `androidtv` |
| Android TV | `android_tv` | ADB via HA `androidtv` |
| LG webOS TV | `lg_webos` | HA `webostv` integration |
| Samsung TV | `samsung_tv` | HA `samsungtv` integration |
| Denon AVR | `denon_avr` | HA `denonavr` integration |
| Any HA Remote | `generic` | HA `remote` / `media_player` |

---

## 🎨 Card Configuration

```yaml
type: custom:zentrol-card
entity: remote.zentrol_fire_tv
layout: firetv          # firetv | tv | avr | simple

custom_buttons:
  - name: Netflix
    icon: netflix
    command: netflix
  - name: Sleep
    icon: mdi:power-sleep
    command: sleep

style:
  theme: dark           # dark | light
  button_radius: 12px   # any CSS value

button_overrides:
  power:
    service: switch.toggle
    entity_id: switch.tv_power
```

---

## 📡 Services

| Service | Description |
|---------|-------------|
| `zentrol.send_command` | Send universal command to device |
| `zentrol.launch_app` | Launch app by ID or name |
| `zentrol.custom_action` | Execute custom action |

---

## 🏗️ Architecture

```
Zentrol Card → Service Call → Controller → Adapter → HA Integration → Device
```

- **Controller** handles retry logic (3 attempts, exponential backoff)
- **Command Registry** defines 35+ universal commands
- **Adapters** translate commands to device-specific protocols
- **Coordinator** polls device state (power, volume, app)

---

## 📄 License

MIT License — see [LICENSE](LICENSE)

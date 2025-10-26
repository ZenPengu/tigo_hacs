# Taptap Solar Monitor

[![GitHub Release](https://img.shields.io/github/release/ZenPengu/tigo_hacs.svg)](https://github.com/ZenPengu/tigo_hacs/releases)
[![License](https://img.shields.io/github/license/ZenPengu/tigo_hacs.svg)](LICENSE)

Home Assistant integration for Tigo Solar systems via the Taptap protocol.

## Features

- Direct local access via HTTP API
- Real-time monitoring: Voltage, Current, Power, Temperature, Signal Strength
- Energy Dashboard compatible
- UI configuration (no YAML)
- Multi-language support (EN/DE)

## Requirements

- Home Assistant 2023.1+
- [Taptap server](https://github.com/ZenPengu/tigo_server) running on port 8080

## Installation

### HACS

1. Open HACS → Integrations
2. Click ⋮ → Custom repositories
3. Add: `https://github.com/ZenPengu/tigo_hacs`
4. Category: Integration
5. Download "Taptap Solar Monitor"
6. Restart Home Assistant

### Manual

1. Copy `custom_components/taptap` to your HA `custom_components` folder
2. Restart Home Assistant

## Configuration

1. Settings → Devices & Services → Add Integration
2. Search "Taptap Solar Monitor"
3. Enter:
   - **Host**: IP or hostname (e.g., `192.168.1.100`)
   - **Port**: `8080` (default)
   - **Update Interval**: `30` seconds (default)

## Sensors

Each Tigo module provides:

| Sensor | Unit | Description |
|--------|------|-------------|
| Voltage In | V | Input from panel |
| Voltage Out | V | Output to string |
| Current | A | Current flow |
| Power | W | Power output |
| Temperature | °C | Module temp |
| Signal Strength | dBm | RF quality |
| DC-DC Duty Cycle | % | Converter duty |
| Gateway ID | - | Gateway identifier |

## Energy Dashboard

1. Settings → Dashboards → Energy
2. Solar Panels → Add Solar Production
3. Select your module power sensors

## Troubleshooting

**Integration not appearing**
- Check files in `/config/custom_components/taptap/`
- View logs: Settings → System → Logs
- Restart Home Assistant

**Cannot connect**
```bash
curl http://YOUR_IP:8080/api/devices
```
- Verify Taptap server is running
- Check firewall (port 8080)
- Use IP address instead of hostname

**No sensor data**
- Open Taptap web UI: `http://YOUR_IP:8080`
- Verify modules show data
- Check update interval (10-30s recommended)

**Debug logging**
```yaml
# configuration.yaml
logger:
  logs:
    custom_components.taptap: debug
```

## Support

- Issues: [GitHub Issues](https://github.com/ZenPengu/tigo_hacs/issues)
- Taptap Server: [tigo_server](https://github.com/ZenPengu/tigo_server)
- Original Taptap Protocol: [willglynn/taptap](https://github.com/willglynn/taptap)

## License

MIT License

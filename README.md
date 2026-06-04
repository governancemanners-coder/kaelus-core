# Kaëlus Core Hub

**Your AI Agent Command Center.**

Forked from [AI Hub](https://github.com/SilentCoderHere/aihub) by SilentCoderHere. Rebranded and customized for multi-agent management and OpenClaw integration.

## What is Kaëlus Core?

Kaëlus Core is a centralized hub for managing multiple AI agents and assistants. It brings together:
- **Cloud AI Services**: ChatGPT, Claude, Kimi, Gemini, and 90+ others
- **Local AI Agents**: OpenClaw-powered agents running on your infrastructure
- **Custom Agent Endpoints**: Your own AI services and APIs

## Features

- 🎨 **Material You design** with dynamic colors
- 🔄 **Fully customizable** service list
- 📱 **Tabbed browsing** with persistent sessions
- 🔒 **Privacy-first** - blocks trackers by default
- 🔌 **OpenClaw integration** - connect to your local agent network
- ⚡ **Lightweight & optimized**

## Architecture

```
Kaëlus Core Hub
├── WebView Layer (AI services)
├── Agent Bridge (OpenClaw connector)
├── Service Config (JSON-based)
└── Domain Filter (Privacy protection)
```

## Service Configuration

Services are loaded from a remote JSON config. Default endpoint:
```
https://kaeluscore.github.io/hub-config-data/ai_services_list.json
```

Format:
```json
{
  "version": "1.0.0",
  "ai_services": [
    ["Name", "URL", "Category", "Description", "HEXCOLOR"]
  ]
}
```

## Building

```bash
./gradlew assembleDebug
```

## OpenClaw Integration

Kaëlus Core can connect to your OpenClaw instance to:
- Display agent status
- Route messages between agents
- Trigger agent workflows
- Monitor agent health

## License

GNU General Public License v3.0 (same as original AI Hub)

## Credits

- Original app: [SilentCoderHere/aihub](https://github.com/SilentCoderHere/aihub)
- Modified by: Kaëlus Core Team

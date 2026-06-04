# Kaëlus Core Hub - AI Agent Aggregation

## Overview
Forked from AI Hub (SilentCoderHere/aihub) to create a centralized hub for managing multiple AI agents.

## Original Architecture
- **Platform**: Android app (Kotlin + Jetpack Compose)
- **Core**: WebView wrapper that loads AI services from remote JSON config
- **Privacy**: Blocks trackers, no data collection, open-source
- **Services**: 90+ AI services loaded from `https://silentcoderhere.github.io/aihub-config-data/ai_services_list.json`

## Key Components
1. **AiService** model: id, name, url, category, description, accentColor
2. **AiHubScreen**: Main UI with drawer navigation, WebView tabs, settings
3. **DomainConfigUpdater**: Fetches remote service list and domain blocking rules
4. **WebView wrapper**: Loads each AI service in its own WebView with session persistence

## Modifications Needed for Kaëlus Core
1. **Rename package**: `com.foss.aihub` → `com.kaeluscore.hub`
2. **Rebrand**: AI Hub → Kaëlus Core
3. **Custom service list**: Point to our own config endpoint instead of SilentCoderHere's
4. **Add agent-specific features**: 
   - Agent status indicators
   - Cross-agent message passing
   - Unified notification system
5. **OpenClaw integration**: Connect to local OpenClaw instance for agent management

## Service Config Format
```json
{
  "version": "1.0.0",
  "ai_services": [
    ["Name", "URL", "Category", "Description", "HEXCOLOR"]
  ]
}
```

## VM Details (from screenshots)
- **Host**: 35.235.241.18
- **User**: sean_ak_manners
- **Issue**: SSH key was overwritten (used `>` instead of `>>`)
- **Status**: Currently unreachable - may need GCP console access to fix

## Next Steps
1. Fix SSH access to VM
2. Clone this repo to VM
3. Set up OpenClaw pipeline duplication
4. Configure custom domain for service list
5. Build and test APK

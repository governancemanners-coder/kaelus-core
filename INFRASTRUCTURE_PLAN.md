# Kaëlus Core Hub — VM Infrastructure Deployment Plan

> **Target VM**: GCP `us-central1-a` — `openclaw` instance  
> **User**: `sean_ak_manners`  
> **IP**: `35.235.241.18`  
> **Purpose**: Duplicate the current OpenClaw pipeline so Kaëlus Core Hub can reach it, and host the remote config endpoint for the Android app.

---

## Table of Contents

1. [VM Access Recovery](#1-vm-access-recovery)
2. [OpenClaw Components to Install](#2-openclaw-components-to-install)
3. [Pipeline Duplication](#3-pipeline-duplication)
4. [Config Files Needed](#4-config-files-needed)
5. [Step-by-Step Setup Instructions](#5-step-by-step-setup-instructions)
6. [Kaëlus Core Config Endpoint](#6-kaeluscore-config-endpoint)
7. [Verification Checklist](#7-verification-checklist)

---

## 1. VM Access Recovery

### Problem
SSH key was overwritten in `~/.ssh/authorized_keys` (used `>` instead of `>>`). VM is unreachable via SSH.

### Fix (must be done via GCP Console)

1. Open [GCP Console](https://console.cloud.google.com) → Compute Engine → VM instances
2. Click `openclaw` → **SSH** → **Open in browser window**
3. Inside the browser SSH session, run:

```bash
# Append the correct key (use >> not >)
echo "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQCqL0q659gyc8yfHeZPUW/... sean_ak_manners@instance-20260525-145953" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

4. Verify from local terminal:
```bash
gcloud compute ssh --zone "us-central1-a" "openclaw" --project "kaelus-prime"
```

---

## 2. OpenClaw Components to Install

The current host runs OpenClaw with the following components. The VM must replicate this exactly.

### Core
| Component | Current Version | VM Requirement |
|-----------|----------------|---------------|
| OpenClaw Gateway | 2026.3.13 | Install same version |
| Node.js | v22.22.2 | Install Node 22 LTS |

### Active Extensions
| Extension | Source | Purpose |
|-----------|--------|---------|
| `kimi-claw` | Bundled / local path | Bridges Kimi IM to OpenClaw Gateway |
| `kimi-search` | Bundled / local path | Web search capability |
| `openclaw-weixin` | npm `@tencent-weixin/openclaw-weixin@1.0.3` | WeChat integration |
| `compaction-notice` | Bundled | Session compaction notifications |

### Active Skills
| Skill | Location | Purpose |
|-------|----------|---------|
| `clawhub` | `/usr/lib/node_modules/openclaw/skills/clawhub/` | Skill discovery & install |
| `healthcheck` | `/usr/lib/node_modules/openclaw/skills/healthcheck/` | Security hardening |
| `node-connect` | `/usr/lib/node_modules/openclaw/skills/node-connect/` | Node pairing diagnostics |
| `skill-creator` | `~/.openclaw/skills/skill-creator-2-0.1.0/` | Create new skills |
| `weather` | `/usr/lib/node_modules/openclaw/skills/weather/` | Weather queries |
| `automation-workflows` | `~/.openclaw/skills/automation-workflows-0.1.0/` | Workflow automation |
| `docx` | `~/.openclaw/skills/docx/` | Word document handling |
| `find-skills` | `~/.openclaw/workspace/skills/find-skills/` | Skill discovery (priority) |
| `kimiclaw-android-sdcard` | `~/.openclaw/skills/kimiclaw-android-sdcard/` | Android file management |
| `android-app-control` | `~/.openclaw/skills/kimiclaw-app-control/` | Android UI automation |
| `pdf` | `~/.openclaw/skills/pdf/` | PDF creation/processing |
| `self-improvement` | `~/.openclaw/skills/self-improving-agent-3.0.16/` | Error learning |
| `skill-vetter` | `~/.openclaw/skills/skill-vetter-1.0.0/` | Security vetting |
| `xlsx` | `~/.openclaw/skills/xlsx/` | Excel/spreadsheet handling |
| `kimiim-cli` | `~/.openclaw/workspace/skills/kimiim/` | Kimi IM group chat |
| `skillhub-preference` | `~/.openclaw/workspace/skills/skillhub-preference/` | Skillhub discovery |

### Workspace Files to Replicate
| File | Path | Purpose |
|------|------|---------|
| `SOUL.md` | `~/.openclaw/workspace/SOUL.md` | Agent personality |
| `AGENTS.md` | `~/.openclaw/workspace/AGENTS.md` | Agent behavior rules |
| `IDENTITY.md` | `~/.openclaw/workspace/IDENTITY.md` | Identity config |
| `USER.md` | `~/.openclaw/workspace/USER.md` | User memory |
| `TOOLS.md` | `~/.openclaw/workspace/TOOLS.md` | Local tool notes |
| `HEARTBEAT.md` | `~/.openclaw/workspace/HEARTBEAT.md` | Heartbeat tasks (if exists) |

---

## 3. Pipeline Duplication

### 3.1 What the Pipeline Does

The current setup on the host is a **Kimi Claw** instance that:

1. **Receives messages** from Kimi IM via WebSocket (`wss://www.kimi.com/api-claw/bots/agent-ws`)
2. **Processes requests** using the `kimi-coding/k2p6` model via Kimi Code Gateway
3. **Executes tools** (shell, browser, web search, file read/write, etc.)
4. **Replies** back through the Kimi Claw bridge

### 3.2 What to Duplicate on the VM

The VM will run a **second OpenClaw instance** that can:

1. **Host a local Gateway** for Kaëlus Core Hub to connect to
2. **Run the same extensions** so agents have identical capabilities
3. **Host the config endpoint** (`kaeluscore.github.io` equivalent) for the Android app
4. **Optionally** bridge to Kimi IM as well (if desired for redundancy)

### 3.3 Architecture

```
┌─────────────────┐     WebSocket      ┌──────────────────┐
│  Kimi IM Cloud  │◄──────────────────►│  Host OpenClaw   │  (primary)
│                 │                    │  (current)       │
└─────────────────┘                    └──────────────────┘
                                              │
                                              │ (optional sync)
┌─────────────────┐     HTTP/WS        ┌──────────────────┐
│  Kaëlus Core Hub   │◄──────────────────►│  VM OpenClaw     │  (secondary)
│  (Android app)  │   localhost:3000   │  (this plan)     │
└─────────────────┘                    └──────────────────┘
                                              │
                                              │ serves
                                       ┌──────┴──────┐
                                       │  Config     │
                                       │  Endpoint   │
                                       │  (GitHub    │
                                       │   Pages)    │
                                       └─────────────┘
```

---

## 4. Config Files Needed

### 4.1 `openclaw.json` (Main Config)

Create at `~/.openclaw/openclaw.json` on the VM. **CRITICAL**: Do NOT copy API keys from the host config. Use fresh tokens or the user's provided token.

Template (keys redacted — fill in during deployment):

```json
{
  "meta": {
    "lastTouchedVersion": "2026.3.13",
    "lastTouchedAt": ""
  },
  "agents": {
    "defaults": {
      "compaction": {
        "mode": "safeguard"
      },
      "model": {
        "primary": "kimi-coding/k2p6"
      },
      "workspace": "~/.openclaw/workspace"
    }
  },
  "commands": {
    "native": "auto",
    "nativeSkills": "auto",
    "restart": true,
    "ownerDisplay": "raw"
  },
  "hooks": {
    "internal": {
      "enabled": true,
      "entries": {
        "memory-stm-refresh": {
          "enabled": true
        }
      }
    }
  },
  "plugins": {
    "load": {
      "paths": [
        "/home/sean_ak_manners/.openclaw/extensions/kimi-claw"
      ]
    },
    "entries": {
      "kimi-claw": {
        "enabled": true,
        "config": {
          "bridge": {
            "url": "wss://www.kimi.com/api-claw/bots/agent-ws",
            "kimiapiHost": "https://www.kimi.com/api-claw",
            "promptTimeoutMs": 1800000,
            "kimiCodeBaseURL": "https://agent-gw.kimi.com/coding",
            "kimiCodeAPIKey": "<FILL_IN>",
            "kimiPluginAPIKey": "<FILL_IN>",
            "token": "<FILL_IN>",
            "botId": "<FILL_IN>"
          }
        }
      },
      "kimi-search": {
        "enabled": true
      },
      "openclaw-weixin": {
        "enabled": true
      }
    },
    "installs": {
      "openclaw-weixin": {
        "source": "npm",
        "spec": "@tencent-weixin/openclaw-weixin@compat-host-gte2026.3.0-lt2026.3.22",
        "installPath": "/home/sean_ak_manners/.openclaw/extensions/openclaw-weixin",
        "version": "1.0.3"
      }
    },
    "deny": [
      "bluebubbles", "discord", "googlechat", "imessage", "irc", "line",
      "matrix", "mattermost", "msteams", "nextcloud-talk", "nostr", "signal",
      "slack", "synology-chat", "tlon", "twitch", "whatsapp", "zalo", "zalouser",
      "ollama", "vllm", "sglang", "copilot-proxy", "google-gemini-cli-auth",
      "qwen-portal-auth", "minimax-portal-auth", "feishu", "telegram", "openclaw-weixin"
    ]
  },
  "gateway": {
    "mode": "local",
    "auth": {
      "token": "<GENERATE_NEW_UUID>"
    }
  },
  "models": {
    "providers": {
      "kimi-coding": {
        "baseUrl": "https://agent-gw.kimi.com/coding",
        "api": "anthropic-messages",
        "models": [
          {
            "id": "k2p6",
            "name": "k2p6",
            "contextWindow": 131072,
            "maxTokens": 32768,
            "headers": {
              "X-Kimi-Claw-ID": "<FILL_IN>"
            }
          }
        ],
        "apiKey": "<FILL_IN>",
        "headers": {
          "X-Kimi-Claw-ID": "<FILL_IN>"
        }
      }
    }
  },
  "env": {
    "KIMI_API_KEY": "<FILL_IN>",
    "KIMI_PLUGIN_API_KEY": "<FILL_IN>"
  }
}
```

### 4.2 Gateway Token

Generate a fresh gateway auth token:
```bash
uuidgen
# or
python3 -c "import uuid; print(uuid.uuid4())"
```

### 4.3 Cron Jobs

Current host has empty cron (`jobs.json: []`). No cron jobs to migrate unless user adds them later.

### 4.4 Android App Constants

The app currently points to:
```kotlin
const val CLOUD_BASE_URL = "https://kaeluscore.github.io/hub-config-data/"
```

For VM-local testing, this can stay as-is (GitHub Pages). For a self-hosted config, change to:
```kotlin
const val CLOUD_BASE_URL = "http://<VM_IP>:8080/hub-config-data/"
```

---

## 5. Step-by-Step Setup Instructions

### Phase 0: Prerequisites

**0.1. Ensure VM SSH access is fixed** (see Section 1)

**0.2. Verify VM specs**
```bash
# On VM
cat /etc/os-release
free -h
df -h
node --version  # should be v22+ or install it
```

### Phase 1: Install OpenClaw on VM

**1.1. Install Node.js 22 LTS** (if not present)
```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs
node --version  # verify: v22.x.x
```

**1.2. Install OpenClaw CLI**
```bash
npm install -g openclaw@2026.3.13
openclaw --version
```

**1.3. Initialize OpenClaw config directory**
```bash
mkdir -p ~/.openclaw/workspace
mkdir -p ~/.openclaw/extensions
mkdir -p ~/.openclaw/skills
mkdir -p ~/.openclaw/cron
```

### Phase 2: Copy Extensions

**2.1. Copy `kimi-claw` extension**
```bash
# From host (run on current host)
scp -r ~/.openclaw/extensions/kimi-claw sean_ak_manners@35.235.241.18:~/.openclaw/extensions/

# Or clone from source if available
```

**2.2. Copy `kimi-search` extension**
```bash
scp -r ~/.openclaw/extensions/kimi-search sean_ak_manners@35.235.241.18:~/.openclaw/extensions/
```

**2.3. Copy `compaction-notice` extension**
```bash
scp -r ~/.openclaw/extensions/compaction-notice sean_ak_manners@35.235.241.18:~/.openclaw/extensions/
```

**2.4. Install `openclaw-weixin` via npm**
```bash
# On VM
cd ~/.openclaw/extensions
npm install @tencent-weixin/openclaw-weixin@1.0.3
```

### Phase 3: Copy Skills

**3.1. Copy system skills**
```bash
# From host
sudo scp -r /usr/lib/node_modules/openclaw/skills/clawhub \
  /usr/lib/node_modules/openclaw/skills/healthcheck \
  /usr/lib/node_modules/openclaw/skills/node-connect \
  /usr/lib/node_modules/openclaw/skills/weather \
  sean_ak_manners@35.235.241.18:/tmp/skills/

# On VM
sudo mkdir -p /usr/lib/node_modules/openclaw/skills/
sudo mv /tmp/skills/* /usr/lib/node_modules/openclaw/skills/
```

**3.2. Copy user skills**
```bash
# From host
scp -r ~/.openclaw/skills/skill-creator-2-0.1.0 \
  ~/.openclaw/skills/automation-workflows-0.1.0 \
  ~/.openclaw/skills/docx \
  ~/.openclaw/skills/kimiclaw-android-sdcard \
  ~/.openclaw/skills/kimiclaw-app-control \
  ~/.openclaw/skills/pdf \
  ~/.openclaw/skills/self-improving-agent-3.0.16 \
  ~/.openclaw/skills/skill-vetter-1.0.0 \
  ~/.openclaw/skills/xlsx \
  sean_ak_manners@35.235.241.18:~/.openclaw/skills/

scp -r ~/.openclaw/workspace/skills/find-skills \
  ~/.openclaw/workspace/skills/kimiim \
  ~/.openclaw/workspace/skills/skillhub-preference \
  sean_ak_manners@35.235.241.18:~/.openclaw/workspace/skills/
```

### Phase 4: Copy Workspace Files

**4.1. Copy workspace context files**
```bash
# From host
scp ~/.openclaw/workspace/SOUL.md \
  ~/.openclaw/workspace/AGENTS.md \
  ~/.openclaw/workspace/IDENTITY.md \
  ~/.openclaw/workspace/USER.md \
  ~/.openclaw/workspace/TOOLS.md \
  sean_ak_manners@35.235.241.18:~/.openclaw/workspace/
```

**4.2. Copy Kaëlus Core Hub project**
```bash
# From host
scp -r ~/.openclaw/workspace/kaeluscore-hub \
  sean_ak_manners@35.235.241.18:~/.openclaw/workspace/
```

### Phase 5: Write Config Files

**5.1. Write `openclaw.json`**
```bash
# On VM
cat > ~/.openclaw/openclaw.json << 'EOF'
<paste the template from Section 4.1, filling in real values>
EOF
```

**5.2. Set correct permissions**
```bash
chmod 600 ~/.openclaw/openclaw.json
chmod 600 ~/.openclaw/identity/device-auth.json 2>/dev/null || true
```

**5.3. Write empty cron file**
```bash
echo '{"version": 1, "jobs": []}' > ~/.openclaw/cron/jobs.json
```

### Phase 6: Start OpenClaw Gateway

**6.1. Start the gateway**
```bash
openclaw gateway start
```

**6.2. Verify it's running**
```bash
openclaw gateway status
# Should show: running, mode: local, port: 3000 (default)
```

**6.3. Check logs**
```bash
openclaw gateway logs
# Or check systemd/journal if running as service
```

### Phase 7: Set Up Config Endpoint

**7.1. Option A: GitHub Pages (recommended)**

Create a repo `kaeluscore/hub-config-data` on GitHub and enable Pages:

```bash
# On VM (or locally)
mkdir hub-config-data
cd hub-config-data
git init
git remote add origin https://github.com/kaeluscore/hub-config-data.git

# Copy the config files
cp ~/.openclaw/workspace/kaeluscore-hub/app/src/main/assets/ai_services_list.json .
cp ~/.openclaw/workspace/kaeluscore-hub/app/src/main/assets/domain_filtering_rules.json . 2>/dev/null || echo '{"version":"1.0.0","service_domains":{},"always_blocked_domains":[],"common_auth_domains":[],"tracking_params":[]}' > domain_filtering_rules.json

git add .
git commit -m "Initial Kaëlus Core config"
git push -u origin main
```

Enable GitHub Pages in repo settings → Pages → Source: main branch.

**7.2. Option B: Self-hosted on VM**

If using a custom domain or VM IP:
```bash
# On VM — simple Python HTTP server for testing
mkdir -p ~/hub-config-data
cp ~/.openclaw/workspace/kaeluscore-hub/app/src/main/assets/ai_services_list.json ~/hub-config-data/
cd ~/hub-config-data
python3 -m http.server 8080 &
```

Update `Constants.kt`:
```kotlin
const val CLOUD_BASE_URL = "http://35.235.241.18:8080/"
```

### Phase 8: Configure Kaëlus Core App for VM

**8.1. Update service list to point to VM**

Edit `~/.openclaw/workspace/kaeluscore-hub/app/src/main/assets/ai_services_list.json`:

```json
{
  "version": "1.0.0-kaeluscore",
  "ai_services": [
    ["Kimi", "https://kimi.moonshot.cn/", "Agent", "Moonshot AI assistant", "FF6B6B"],
    ["ChatGPT", "https://chatgpt.com/", "Agent", "OpenAI conversational AI", "10A37F"],
    ["Claude", "https://claude.ai/chat", "Agent", "Anthropic AI assistant", "673AB7"],
    ["Gemini", "https://gemini.google.com/", "Agent", "Google AI assistant", "4285F4"],
    ["Grok", "https://grok.com/", "Agent", "xAI assistant", "E91E63"],
    ["Deepseek", "https://chat.deepseek.com/", "Agent", "DeepSeek AI", "00ACC1"],
    ["Perplexity", "https://www.perplexity.ai/", "Research", "AI search engine", "00AB97"],
    ["OpenClaw VM", "http://35.235.241.18:3000", "Local", "VM OpenClaw gateway", "FF5722"],
    ["Conductor", "http://localhost:3001", "Local", "Agent orchestrator", "9C27B0"],
    ["Duck AI", "https://duck.ai/", "Privacy", "Privacy-focused AI", "8B7355"],
    ["Venice", "https://venice.ai/chat", "Privacy", "Private AI chat", "9C27B0"],
    ["Mistral", "https://chat.mistral.ai/", "Agent", "Mistral AI", "3F51B5"],
    ["Qwen", "https://chat.qwen.ai/", "Agent", "Alibaba Qwen", "6D00"],
    ["Copilot", "https://copilot.microsoft.com/", "Agent", "Microsoft Copilot", "0078D4"],
    ["Blackbox", "https://app.blackbox.ai/", "Coding", "AI code assistant", "5722"]
  ]
}
```

**8.2. Rebuild APK**
```bash
cd ~/.openclaw/workspace/kaeluscore-hub
./gradlew assembleDebug
# APK will be at: app/build/outputs/apk/debug/app-debug.apk
```

---

## 6. Kaëlus Core Config Endpoint

### File Structure (GitHub Pages)

```
kaeluscore.github.io/hub-config-data/
├── ai_services_list.json
└── domain_filtering_rules.json
```

### `ai_services_list.json`

Already created in the project. This is the master list of all AI services the app will display.

### `domain_filtering_rules.json`

Create if not present:
```json
{
  "version": "1.0.0",
  "service_domains": {},
  "always_blocked_domains": [
    "google-analytics.com",
    "googletagmanager.com",
    "doubleclick.net",
    "facebook.com",
    "fbcdn.net"
  ],
  "common_auth_domains": [
    "accounts.google.com",
    "login.microsoftonline.com",
    "appleid.apple.com"
  ],
  "tracking_params": [
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid"
  ]
}
```

---

## 7. Verification Checklist

After deployment, verify each item:

| # | Check | Command / Method |
|---|-------|-----------------|
| 1 | SSH to VM works | `gcloud compute ssh --zone us-central1-a openclaw` |
| 2 | Node.js installed | `node --version` → v22.x |
| 3 | OpenClaw installed | `openclaw --version` → 2026.3.13 |
| 4 | Gateway running | `openclaw gateway status` |
| 5 | Gateway reachable from host | `curl http://35.235.241.18:3000/health` (or whatever health endpoint) |
| 6 | Extensions loaded | Check `openclaw gateway logs` for extension init messages |
| 7 | Skills available | `ls ~/.openclaw/skills/` and `/usr/lib/node_modules/openclaw/skills/` |
| 8 | Config endpoint reachable | `curl https://kaeluscore.github.io/hub-config-data/ai_services_list.json` |
| 9 | APK builds | `./gradlew assembleDebug` succeeds |
| 10 | App loads services | Install APK, open app, services appear in drawer |
| 11 | Local agent tab works | Tap "OpenClaw VM", WebView loads `http://35.235.241.18:3000` |

---

## Appendix A: One-Shot Deployment Script

Save this as `deploy_vm.sh` and run on the VM after SSH access is restored:

```bash
#!/bin/bash
set -e

USER="sean_ak_manners"
VM_IP="35.235.241.18"

echo "=== Kaëlus Core Hub VM Deployment ==="

# 1. Install Node.js
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs git

# 2. Install OpenClaw
npm install -g openclaw@2026.3.13

# 3. Create directories
mkdir -p ~/.openclaw/{workspace,extensions,skills,cron,identity}

# 4. Write empty cron
echo '{"version": 1, "jobs": []}' > ~/.openclaw/cron/jobs.json

# 5. Placeholder for openclaw.json
echo "WARNING: You must manually create ~/.openclaw/openclaw.json with your API keys"

# 6. Start gateway (will fail without config, but verifies install)
echo "OpenClaw installed. Next steps:"
echo "  1. Copy extensions from host"
echo "  2. Copy skills from host"
echo "  3. Write ~/.openclaw/openclaw.json"
echo "  4. Run: openclaw gateway start"

echo "=== Done ==="
```

---

## Appendix B: Troubleshooting

### Gateway won't start
```bash
# Check for port conflicts
sudo lsof -i :3000

# Check logs
openclaw gateway logs --follow

# Try different port
openclaw gateway start --port 3002
```

### Extensions fail to load
```bash
# Check extension paths in openclaw.json match actual paths
ls -la ~/.openclaw/extensions/

# Re-install npm extensions
cd ~/.openclaw/extensions
rm -rf openclaw-weixin
npm install @tencent-weixin/openclaw-weixin@1.0.3
```

### Android app can't reach VM
```bash
# Check firewall rules in GCP Console
# VM instance → Edit → Network tags → allow-openclaw
# Create firewall rule: TCP 3000, source 0.0.0.0/0 (or your IP)

# Test from local machine
curl http://35.235.241.18:3000
```

### SSH still broken after GCP console fix
```bash
# In GCP browser SSH, also check:
sudo systemctl restart sshd
sudo chmod 700 ~/.ssh
sudo chmod 600 ~/.ssh/authorized_keys
sudo chown sean_ak_manners:sean_ak_manners ~/.ssh ~/.ssh/authorized_keys
```

---

## Notes for Deploying Agent

- **API keys are sensitive** — do not commit `openclaw.json` to git. Use environment variables or a secrets manager if possible.
- The token `Maton ali v2.69dGoSlfdcprzb88ACjc-6OA6Ap3TAuZGAFNXECigy8My9XxeYypfhnUr9JfRQhub1wjBxG8rFLO17Sjt8lMmtDrCaClNBCleiBpx9WkBB16r5-wd8raQQWL` from the user's message has **not been identified** — ask the user what it's for before using it.
- The VM OpenClaw instance can run **independently** from the host (its own Kimi bot ID, etc.) or as a **secondary node** connected to the same Kimi account. Decide based on whether the user wants redundancy or separation.
- For production, consider running OpenClaw as a **systemd service** instead of manually started.

---

*Plan version: 1.0*  
*Created: 2026-06-04*  
*For: Kaëlus Core Hub infrastructure deployment*

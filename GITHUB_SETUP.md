# Kaëlus Core Hub - GitHub Setup Guide

## Your Project is Ready

The Kaëlus Core Hub Android project is fully prepared at:
**`/root/.openclaw/workspace/kaeluscore-hub`**

## What's Included

✅ Rebranded from AI Hub (com.kaeluscore.hub)  
✅ Custom service list with your agents  
✅ GitHub Actions CI/CD for automatic APK builds  
✅ OpenClaw/Conductor local endpoints configured  
✅ Complete infrastructure deployment plan  

## Quick Start - Push to GitHub

### Option 1: Create Repo on GitHub.com

1. Go to https://github.com/new
2. Name: `kaeluscore-hub`
3. Description: `Kaëlus Core Hub - AI Agent Command Center for Android`
4. Make it Public or Private (your choice)
5. **Do NOT initialize with README** (we already have one)
6. Click **Create repository**

### Option 2: Push the Code

After creating the empty repo, run these commands from this host:

```bash
cd /root/.openclaw/workspace/kaeluscore-hub

# Add your GitHub repo as remote
git remote add origin https://github.com/YOUR_USERNAME/kaeluscore-hub.git

# Push everything
git push -u origin master
```

You'll be prompted for your GitHub username and password/token.

### Option 3: If You Have a GitHub Token

```bash
cd /root/.openclaw/workspace/kaeluscore-hub
git remote add origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/kaeluscore-hub.git
git push -u origin master
```

## What Happens After Push

1. **GitHub Actions automatically triggers** on the first push
2. It will build the Debug APK (takes ~5-10 minutes)
3. You can download the APK from the Actions tab
4. Every future push will rebuild the APK automatically

## Accessing the Built APK

1. Go to your GitHub repo → **Actions** tab
2. Click on the latest workflow run
3. Scroll down to **Artifacts**
4. Download `kaeluscore-debug-apk`
5. Install on your Android device

## Alternative: Build Locally

If you have Android Studio:
```bash
git clone https://github.com/YOUR_USERNAME/kaeluscore-hub.git
cd kaeluscore-hub
./gradlew assembleDebug
# APK will be at: app/build/outputs/apk/debug/app-debug.apk
```

## Token Note

The token you provided earlier (`Maton ali v2.69dGoSlfdcprzb88...`) doesn't appear to be a GitHub token. If it's for a different service (Kimi API? Vercel? Something else?), let me know and I'll integrate it properly.

## Next Steps

1. **Push to GitHub** (instructions above)
2. **Wait for CI/CD** to build the APK (~5-10 min)
3. **Download and test** on your Android device
4. **Meanwhile**: Set up the new VM with the "in-house doctor" claw role

## Files You Should Review

- `app/src/main/assets/ai_services_list.json` - Your custom agent list
- `app/src/main/java/com/kaeluscore/hub/utils/Constants.kt` - Config endpoints
- `INFRASTRUCTURE_PLAN.md` - Full VM deployment guide
- `KAELUS_CORE_PLAN.md` - Technical architecture notes

---

**Want me to do something else?**
- Set up the new VM deployment plan?
- Configure the "in-house doctor" claw role?
- Add more features to the Android app?
- Something else entirely?

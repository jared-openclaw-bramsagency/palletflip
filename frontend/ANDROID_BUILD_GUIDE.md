# Building Pallet Flipper Lister for Google Play Store

## What This Is
The Android app is a Capacitor wrapper around your live web app at `palletflipapp.com`. 
It loads your website inside a native Android shell, giving users a native app experience 
from the Play Store while you maintain just one codebase.

## App Details
- **App Name:** Pallet Flipper Lister
- **Package ID:** com.palletflipperlister.app
- **Web URL:** https://palletflipapp.com

## Prerequisites
You need these on your local machine (NOT on Emergent):
1. **Android Studio** — Download from https://developer.android.com/studio
2. **Java JDK 17+** — Android Studio installs this
3. **Node.js 18+** and **yarn**

## Steps to Build the APK

### 1. Download the code from Emergent
Download your project files, or clone from git if you've pushed there.

### 2. Install dependencies
```bash
cd frontend
yarn install
```

### 3. Build the web app
```bash
yarn build
```

### 4. Sync with Android
```bash
npx cap sync android
```

### 5. Open in Android Studio
```bash
npx cap open android
```
This opens the `frontend/android` project in Android Studio.

### 6. Build the APK/AAB
In Android Studio:
- Go to **Build → Generate Signed Bundle / APK**
- Choose **Android App Bundle (AAB)** for Play Store (Google requires AAB)
- Create a new keystore or use an existing one
- Choose **release** build variant
- Click **Finish**

The AAB file will be at: `android/app/build/outputs/bundle/release/app-release.aab`

### 7. Upload to Play Store
1. Go to https://play.google.com/console
2. Create a new app → "Pallet Flipper Lister"
3. Fill in the store listing (description, screenshots, etc.)
4. Upload the AAB file under **Release → Production**
5. Submit for review

## Updating the App
Since the app loads from `palletflipapp.com`, most updates happen automatically 
when you deploy new code to your website. You only need to rebuild and re-upload 
the APK if you change:
- App name or icon
- Capacitor config
- Native plugins
- Android permissions

## App Icon
Replace the icon files in:
- `android/app/src/main/res/mipmap-*/ic_launcher.png`
- `android/app/src/main/res/mipmap-*/ic_launcher_round.png`

Use https://icon.kitchen/ to generate all required sizes from a single image.

## Splash Screen
The splash screen shows for 2 seconds on launch (configured in capacitor.config.json).
Customize colors in `android/app/src/main/res/values/styles.xml`.

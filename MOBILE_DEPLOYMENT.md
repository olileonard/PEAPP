# Mobile Deployment Guide

## Deploying to Android Devices

### Method 1: Buildozer (Recommended)

Buildozer is the official tool for packaging Kivy apps for Android.

#### Prerequisites
- Linux or macOS (Windows users: use WSL2)
- Python 3.8+
- Android SDK (installed by Buildozer)

#### Step 1: Install Buildozer

```bash
# Install dependencies (Ubuntu/Debian)
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev

# Install Buildozer
pip3 install --user buildozer

# Install Cython (required)
pip3 install --user cython
```

#### Step 2: Initialize Buildozer

```bash
cd /path/to/btec-revision-app
buildozer init
```

This creates `buildozer.spec` configuration file.

#### Step 3: Configure buildozer.spec

Edit `buildozer.spec`:

```ini
[app]
title = BTEC Sport Revision
package.name = btecrevision
package.domain = org.btec

# Version
version = 1.0.0

# Requirements
requirements = python3,kivy==2.3.0,anthropic,sqlite3,pyjnius

# Source files
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,db

# Permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# Architecture
android.archs = arm64-v8a,armeabi-v7a

# API level
android.api = 31
android.minapi = 21

# App icon (create icon.png in project root)
icon.filename = %(source.dir)s/icon.png

# Orientation
orientation = portrait

# Android configuration
android.gradle_dependencies = 
fullscreen = 0
```

#### Step 4: Build APK

```bash
# Debug build (for testing)
buildozer android debug

# Release build (for distribution)
buildozer android release
```

The APK will be in `bin/` directory.

#### Step 5: Install on Device

**Via USB:**
```bash
# Enable USB debugging on your Android device
adb install bin/btecrevision-1.0.0-debug.apk
```

**Via File Transfer:**
1. Copy APK to device
2. Enable "Install from Unknown Sources"
3. Open APK file on device
4. Follow installation prompts

### Method 2: Python for Android (Advanced)

For more control over the build process.

```bash
# Install python-for-android
pip install python-for-android

# Create distribution
p4a create --requirements=python3,kivy,anthropic,sqlite3 --arch=arm64-v8a --name=btecrevision --version=1.0.0 --package=org.btec.revision

# Build APK
p4a apk --requirements=python3,kivy,anthropic,sqlite3 --name="BTEC Revision" --package=org.btec.revision --version=1.0.0 --bootstrap=sdl2 --permission INTERNET
```

---

## Deploying to iOS Devices

### Prerequisites
- macOS computer (required)
- Xcode 12+
- iOS Developer Account ($99/year for distribution)

### Method: Kivy-iOS

#### Step 1: Install Kivy-iOS

```bash
# Install dependencies
brew install autoconf automake libtool pkg-config
brew link libtool

# Clone Kivy-iOS
git clone https://github.com/kivy/kivy-ios
cd kivy-ios

# Install toolchain
pip3 install -r requirements.txt
```

#### Step 2: Build Dependencies

```bash
# Build Python and Kivy for iOS
toolchain build python3 kivy

# Build other dependencies
toolchain build sqlite3
```

#### Step 3: Create Xcode Project

```bash
# Create project
toolchain create BTECRevision /path/to/btec_revision_app.py

# This creates BTECRevision-ios directory
```

#### Step 4: Configure in Xcode

1. Open `BTECRevision.xcodeproj` in Xcode
2. Set signing team
3. Configure bundle identifier: `org.btec.revision`
4. Add required capabilities
5. Set deployment target to iOS 13+

#### Step 5: Build and Deploy

**For Testing (TestFlight):**
1. Archive the app in Xcode
2. Upload to App Store Connect
3. Add to TestFlight
4. Share link with testers

**For Production:**
1. Submit for App Store review
2. Wait for approval
3. Release to App Store

---

## Optimizing for Mobile

### 1. Reduce App Size

**Remove unused dependencies:**
```python
# In buildozer.spec, only include what you need
requirements = python3,kivy,anthropic,sqlite3
```

**Compress images:**
```bash
# Use optimized icons and images
optipng icon.png
```

### 2. Optimize Performance

**Pre-generate questions:**
```python
# Add to app initialization
def preload_questions(self):
    """Pre-generate questions for offline use"""
    topics = self.db.get_all_topics()
    for topic in topics:
        questions = self.question_gen.generate_questions(
            topic['name'], 
            topic['description'], 
            count=10
        )
        for q in questions:
            self.db.store_question(topic['id'], q)
```

**Enable caching:**
```python
# In config.py
OFFLINE = {
    'cache_questions_per_topic': 30,
    'auto_cache_on_practice': True,
}
```

### 3. Handle Permissions

**Android (in buildozer.spec):**
```ini
android.permissions = INTERNET,ACCESS_NETWORK_STATE
```

**iOS (in Info.plist):**
```xml
<key>NSAppTransportSecurity</key>
<dict>
    <key>NSAllowsArbitraryLoads</key>
    <true/>
</dict>
```

### 4. Battery Optimization

```python
# Reduce polling and background tasks
TRACKING = {
    'enable_background_sync': False,
    'battery_optimization': True,
}
```

---

## Testing on Mobile

### Android Emulator

```bash
# Create AVD (Android Virtual Device)
avdmanager create avd -n test -k "system-images;android-31;google_apis;x86_64"

# Start emulator
emulator -avd test

# Install app
adb install bin/btecrevision-1.0.0-debug.apk
```

### iOS Simulator

```bash
# List available simulators
xcrun simctl list devices

# Boot simulator
xcrun simctl boot "iPhone 14"

# Install app
xcrun simctl install booted BTECRevision.app
```

### Physical Device Testing

**Android:**
1. Enable Developer Options
2. Enable USB Debugging
3. Connect via USB
4. Run: `adb devices`
5. Install: `adb install app.apk`

**iOS:**
1. Connect device to Mac
2. Trust computer on device
3. Select device in Xcode
4. Click Run

---

## Distribution Options

### 1. Direct Distribution (Android)

**Pros:**
- No app store fees
- Instant updates
- Full control

**Cons:**
- Manual installation
- Security warnings
- No automatic updates

**Steps:**
1. Build release APK
2. Sign APK with release key
3. Share APK file or hosting link
4. Users enable "Unknown Sources"
5. Install APK

### 2. Google Play Store

**Pros:**
- Official distribution
- Automatic updates
- User trust

**Cons:**
- $25 one-time fee
- Review process
- Policy compliance

**Steps:**
1. Create Developer Account
2. Prepare store listing
3. Upload release APK/AAB
4. Complete content rating
5. Submit for review

### 3. Apple App Store

**Pros:**
- iOS ecosystem
- Automatic updates
- Premium perception

**Cons:**
- $99/year fee
- Strict review process
- Mac/Xcode required

**Steps:**
1. Enroll in Developer Program
2. Create App Store Connect record
3. Upload build via Xcode
4. Complete metadata
5. Submit for review

### 4. Enterprise Distribution

For schools/institutions:

**Android:**
- Use Google Play for Education
- Or MDM (Mobile Device Management)
- Or private app distribution

**iOS:**
- Apple School Manager
- Or MDM solution
- Volume Purchase Program

---

## Continuous Integration

### Automated Builds with GitHub Actions

Create `.github/workflows/build.yml`:

```yaml
name: Build Mobile Apps

on:
  push:
    tags:
      - 'v*'

jobs:
  build-android:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      
      - name: Install Buildozer
        run: |
          pip install buildozer
          pip install cython
      
      - name: Build APK
        run: buildozer android debug
      
      - name: Upload APK
        uses: actions/upload-artifact@v2
        with:
          name: android-apk
          path: bin/*.apk
```

---

## Troubleshooting

### Common Android Issues

**Build fails:**
```bash
# Clean and retry
buildozer android clean
buildozer android debug
```

**App crashes on startup:**
- Check logs: `adb logcat | grep python`
- Verify all dependencies included
- Test on different Android versions

**Permissions denied:**
- Add permissions to buildozer.spec
- Request permissions at runtime

### Common iOS Issues

**Code signing error:**
- Verify Apple Developer account
- Check bundle identifier
- Update provisioning profiles

**App rejected:**
- Review App Store guidelines
- Check privacy policy
- Ensure COPPA compliance

**Crash on device:**
- Check device logs in Xcode
- Test on multiple iOS versions
- Verify dependencies compiled

---

## Best Practices

1. **Version Management**
   - Use semantic versioning (1.0.0)
   - Increment for each release
   - Track changes in changelog

2. **Testing**
   - Test on multiple devices
   - Test different OS versions
   - Test offline functionality
   - User acceptance testing

3. **Security**
   - Don't hardcode API keys in app
   - Use environment variables
   - Obfuscate sensitive code
   - Implement certificate pinning

4. **Performance**
   - Minimize app size
   - Optimize images
   - Cache data effectively
   - Profile on low-end devices

5. **Updates**
   - Plan update strategy
   - Maintain backward compatibility
   - Notify users of updates
   - Test updates thoroughly

---

## Resources

### Documentation
- Kivy: https://kivy.org/doc/stable/
- Buildozer: https://buildozer.readthedocs.io/
- Python for Android: https://python-for-android.readthedocs.io/
- Kivy-iOS: https://github.com/kivy/kivy-ios

### Community
- Kivy Discord: https://chat.kivy.org/
- Stack Overflow: [kivy] tag
- GitHub Issues: Project-specific

### Tools
- Android Studio: https://developer.android.com/studio
- Xcode: https://developer.apple.com/xcode/
- TestFlight: https://developer.apple.com/testflight/

---

## Support

For deployment issues:
1. Check Buildozer/Kivy-iOS documentation
2. Review error logs carefully
3. Search community forums
4. Create GitHub issue with details

Remember: Mobile deployment is complex. Take your time, test thoroughly, and don't hesitate to ask for help!

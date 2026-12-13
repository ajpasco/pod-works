# Phone apps

Read this for a product that runs as an app on a phone. Build only the platforms the PRD names.

## Screens

The screen is the phone's, not a browser window. Take screenshots on the emulator or simulator at
its own size. Add a tablet only if the PRD names one. There is no 1280-wide view.

## Android

- **Machine.** A JDK, the Android command-line tools and, through `sdkmanager`, the platform,
  build tools, platform tools, emulator and one system image. Story 0 names these in `README.md`,
  with the commands for a Mac, Linux and Windows, and creates one emulator with `avdmanager`.
- **Run.** Boot the emulator, then `adb wait-for-device`. Build with `./gradlew :app:assembleDebug`,
  install with `adb install -r <apk>` and start with `adb shell am start -n <package>/<activity>`.
- **Drive.** Tap with `adb shell input tap <x> <y>`, type with `adb shell input text`, go back with
  `adb shell input keyevent KEYCODE_BACK`. Read the screen with `adb exec-out uiautomator dump
  /dev/tty`: it gives each element's text and bounds, so tap the middle of what you read.
- **Sample data.** Load it the way `README.md` says, such as a debug-only receiver started with
  `adb shell am broadcast`, never by editing the database file.
- **Screenshots and demos.** `adb exec-out screencap -p > <file>.png`. Record a demo with `adb shell
  screenrecord /sdcard/demo.mp4` (three minutes at most), then `adb pull` it.
- **What a phone does to an app.** Where a row touches open screens, check that it survives a
  rebuilt screen (`adb shell cmd uimode night yes`, then `no`), the app sent to the background
  and back, and, for notifications, the permission granted and refused (`adb shell pm revoke
  <package> android.permission.POST_NOTIFICATIONS`).
- **CI on GitHub's Ubuntu runner.** Run emulator tests on a Gradle-managed device. Before Gradle,
  in `checks/test` and only under `CI`: switch on KVM for the runner user with a udev rule, pass
  `-Pandroid.testoptions.manageddevices.emulator.gpu=swiftshader_indirect`, free about 8 GB of
  disk by removing tool folders the project never uses (such as `/usr/share/dotnet` and
  `/opt/ghc`), and install `libpulse0` when it is missing. Without the space the emulator exits
  with no message. When tests fail, print each failing test and its device log lines, because
  GitHub keeps only the log.

## iOS

Use the Simulator: `xcrun simctl boot`, `install booted <app>`, `launch booted <bundle id>` and
`io booted screenshot <file>.png`. Drive it with UI tests through `xcodebuild test` on a simulator
destination. CI needs a macOS runner.

## Release

A phone app has no host. Keep `release.deploy=no`. The founder installs a signed build by hand,
such as `adb install -r` of the release file, until a store is chosen. Signing keys are founder
settings: accept "later" and ask again before release.

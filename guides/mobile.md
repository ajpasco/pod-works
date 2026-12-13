# Phone apps

Read this for a product that runs as an app on a phone. Build only the platforms the PRD names.

## Screens

The screen is the phone's, not a browser window. Take screenshots on the emulator or simulator at
its own size. Add a tablet only if the PRD names one. There is no 1280-wide view.

## Android

- **Machine.** A JDK, the Android command-line tools and, through `sdkmanager`, the platform,
  build tools, platform tools, emulator and one system image. Story 0 names these in `README.md`
  with the lines that set `JAVA_HOME`, `ANDROID_HOME` and `PATH` for `adb` and `emulator`, because
  a role's shell has none of them, and creates one emulator with `avdmanager`.
- **Run.** Boot the emulator headless (`emulator -avd <name> -no-window -no-audio -no-boot-anim &`),
  then wait until Android is up: `adb wait-for-device shell 'while [ "$(getprop
  sys.boot_completed)" != 1 ]; do sleep 1; done'`. Build with `./gradlew :app:assembleDebug`. For
  a clean start, `adb uninstall <package>` first, since `adb install -r <apk>` keeps old data and
  permissions. Start with `adb shell am start -n <package>/<activity>`.
- **Drive.** Tap with `adb shell input tap <x> <y>`, type with `adb shell input text` (write each
  space as `%s`), scroll with `adb shell input swipe <x1> <y1> <x2> <y2> <ms>`, go back with
  `adb shell input keyevent KEYCODE_BACK`. Read the screen with `adb exec-out uiautomator dump
  /dev/tty`: it gives each element's text and bounds, so tap the middle of what you read. `adb
  logcat` shows crashes.
- **Sample data.** Load it the way `README.md` says, such as a debug-only receiver started with
  `adb shell am broadcast`. QA may change the emulator's database by hand only for a row sample
  data cannot reach, and says so in its report.
- **Screenshots and demos.** `adb exec-out screencap -p > <file>.png`. Record a demo with
  `adb shell screenrecord --time-limit <seconds> /sdcard/demo.mp4 &` while you drive (180 at
  most), then `adb pull` it.
- **What a phone does to an app.** Where a row touches open screens, check that it survives a
  rebuilt screen (`adb shell cmd uimode night yes`, then `no`), the app sent to the background
  and back, the screen locked (`KEYCODE_SLEEP`, `KEYCODE_WAKEUP`), no network (`adb shell cmd
  connectivity airplane-mode enable`) and, for notifications, the permission refused (`adb shell
  pm revoke <package> android.permission.POST_NOTIFICATIONS`, which stops the app; `pm grant`
  undoes it).
- **CI on GitHub's Ubuntu runner.** Run emulator tests on a Gradle-managed device. Before Gradle,
  in `checks/test` and only under `CI`: switch on KVM for the runner user with a udev rule, pass
  `-Pandroid.testoptions.manageddevices.emulator.gpu=swiftshader_indirect`, and leave 8 GB free
  on `/` by removing tool folders the project never uses (such as `/usr/share/dotnet`, `/opt/ghc`
  and `/usr/local/lib/node_modules`; print `df -h /`). Without the space the emulator exits with
  no message. When tests fail, print each failing test and its device log lines, because GitHub
  keeps only the log.
- **When the runner fails and your machine passes.** The runner's emulator is slower than yours
  and a different image: give waits on system screens 30 seconds or more. Do not guess: ask for a
  throwaway pull request that prints diagnostics, read it, and close it.

## iOS

Not yet tried with the kit. Use the Simulator: `xcrun simctl boot <device>`, `install booted
<app>`, `launch booted <bundle id>` and `io booted screenshot <file>.png`. Drive it with UI tests
through `xcodebuild test` on a simulator destination. CI needs a macOS runner, which changes the
kit's `.github/workflows/pod.yml`, so it needs a `Kit-change:` pull request.

## Release

With no server there is no host: keep `release.deploy=no`. The founder installs a signed build by
hand, such as `adb install -r` of the release file, until a store is chosen. Signing keys are
founder settings: accept "later" and ask again before release.

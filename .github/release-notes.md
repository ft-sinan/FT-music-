## FT Music v0.8.2

This pre-release improves Spotify sign-in and library browsing, Canvas retrieval and fallback behavior, and music search. Podcast-specific browsing and playback have been removed. Live Spotify-account and physical-device verification have not been completed, so publish this as a pre-release until those checks are done.

FT Music is a modified fork of [Echo Music](https://github.com/EchoMusicApp/Echo-Music), based on upstream commit `c0de840532aadc36a84475b63291fbc6452a1668`. Source and changes are available under GPLv3; see `android/LICENSE` and `android/UPSTREAM.md` for license and attribution. FT Music is not affiliated with Echo Music.

### What's changed

**Spotify sign-in and library**

- Improves Spotify authentication and the connected-library browsing flow, including clearer handling of loading and account states.
- Keeps connection and library screens responsive when account information is being refreshed or cannot be confirmed.

**Canvas and Search**

- Improves Spotify Canvas retrieval and fallback behavior when a track has no usable Canvas.
- Refines music search and filters unsupported YouTube Music podcast and spoken-audio results from music-focused surfaces.

**Podcasts removed**

- Removes podcast-specific browsing, playback, saved progress, and player routes. Podcast shows and episodes are no longer part of the app's music experience.

### Before installing

This is a **pre-release**. The Spotify flow has not been verified against a live Spotify account, and physical-device verification for this fork has not been completed. Provider services can change their behavior; back up anything important before installing and report problems before treating this build as stable.

**Upgrading:** v0.8.2 uses the same Android application ID (`com.ftmusic.app`) and FT Music signing certificate as v0.8.1, with a higher version code. Install it over the existing app; do not uninstall first, since uninstalling deletes private app data.

### Which APK should I download?

Download **one** APK. All five packages use the same application ID and signing certificate; architecture-specific APKs are smaller. Android 8.0 or newer is required.

- **universal** — supports all four architectures; choose this if unsure.
- **arm64-v8a** — 64-bit ARM, used by most modern phones.
- **armeabi-v7a** — 32-bit ARM, for older phones or phones running 32-bit Android.
- **x86_64** — 64-bit Intel/AMD Android devices and emulators.
- **x86** — 32-bit Intel/AMD Android devices and emulators.

If using ADB, `adb shell getprop ro.product.cpu.abilist` lists the ABIs supported by the installed Android system. A 64-bit processor can still run a 32-bit system; choose a listed ABI or use the universal APK. `SHA256SUMS.txt` contains the download checksums.

YouTube account sync is unchanged. With sync enabled, actions in FT Music can also change liked songs and synced playlists in your YouTube account. YouTube and other third-party services may change or refuse requests at any time; follow their terms and download only content you are permitted to save.

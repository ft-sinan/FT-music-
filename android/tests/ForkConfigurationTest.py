#!/usr/bin/env python3
"""Fast, offline checks for FT Music's Echo fork configuration."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
MAIN = APP / "src/main"
ANDROID = "{http://schemas.android.com/apk/res/android}"


class ForkConfigurationTest(unittest.TestCase):
    def test_ft_identity_and_license(self):
        name = ET.parse(MAIN / "res/values/app_name.xml").find("string[@name='app_name']")
        self.assertEqual(name.text, "FT Music")
        build = (APP / "build.gradle.kts").read_text()
        self.assertIn('applicationId = "com.ftmusic.app"', build)
        self.assertIn('versionCode = ftVersionCode', build)
        self.assertIn('versionName = ftVersionName', build)
        self.assertTrue((MAIN / "res/drawable/ft_launcher.xml").is_file())
        self.assertTrue((MAIN / "res/drawable/ic_launcher_nobg.xml").is_file())
        self.assertIn('GNU GENERAL PUBLIC LICENSE', (ROOT / "LICENSE").read_text())
        self.assertIn('c0de840532aadc36a84475b63291fbc6452a1668', (ROOT / "UPSTREAM.md").read_text())
        about = (MAIN / "kotlin/com/music/echo/ui/screens/settings/AboutScreen.kt").read_text()
        self.assertIn("GPLv3 · No warranty", about)
        self.assertIn("https://github.com/ft-sinan/FT-music-", about)
        self.assertNotIn('Text("Original Echo Music project")', about)
        self.assertIn("Echo Music", (ROOT / "UPSTREAM.md").read_text())
        self.assertIn("https://github.com/EchoMusicApp/Echo-Music", (ROOT / "UPSTREAM.md").read_text())

    def test_visible_ft_branding_and_official_share_links(self):
        # Check translated string values, not internal resource names or retained source notices.
        old_brand = re.compile(r"(?i)(?<![a-z])(echomusic|echo(?:[-\s]+music)?)(?![a-z])")
        for resource in (MAIN / "res").glob("values*/*.xml"):
            for element in ET.parse(resource).getroot():
                if element.tag not in {"string", "string-array", "plurals"}:
                    continue
                self.assertNotRegex("".join(element.itertext()), old_brand, str(resource))
        creator = (MAIN / "kotlin/com/music/echo/ui/screens/settings/CreatorSpace.kt").read_text()
        about = (MAIN / "kotlin/com/music/echo/ui/screens/settings/AboutScreen.kt").read_text()
        self.assertNotIn('"Built on Echo Music', creator)
        self.assertNotIn('"Echo Music creator"', about)
        ytitems = (ROOT / "innertube/src/main/kotlin/com/music/innertube/models/YTItem.kt").read_text()
        self.assertIn("https://music.youtube.com/watch?v=$id", ytitems)
        self.assertNotIn("share.echomusic.fun", ytitems)

    def test_apple_inspired_player_is_the_consistent_default(self):
        defaults = (ROOT / "core/src/main/kotlin/echo/music/iad1tya/constants/PreferenceKeys.kt").read_text()
        self.assertIn("const val USE_NEW_PLAYER_DESIGN = false", defaults)
        self.assertIn("val BACKGROUND_STYLE = PlayerBackgroundStyle.APPLE_MUSIC", defaults)
        kotlin = MAIN / "kotlin/com/music/echo/ui"
        for path in ("screens/settings/AppearanceSettings.kt", "player/Player.kt", "player/Queue.kt"):
            source = (kotlin / path).read_text()
            self.assertIn("rememberPreference(UseNewPlayerDesignKey, defaultValue = DefaultPlayerAppearance.USE_NEW_PLAYER_DESIGN)", source, path)
        for path in ("screens/settings/AppearanceSettings.kt", "player/Player.kt", "player/Thumbnail.kt", "component/Lyrics.kt"):
            source = (kotlin / path).read_text()
            self.assertIn("defaultValue = DefaultPlayerAppearance.BACKGROUND_STYLE", source, path)
        settings = (kotlin / "screens/settings/AppearanceSettings.kt").read_text()
        self.assertIn("checked = !useNewPlayerDesign", settings)
        self.assertIn("onPlayerBackgroundChange(PlayerBackgroundStyle.APPLE_MUSIC)", settings)
        self.assertRegex(settings, r"MiniPlayerBackgroundStyleKey,\s*defaultValue = PlayerBackgroundStyle.DEFAULT")

    def test_player_source_label_is_simple_and_echo_codec_box_is_default(self):
        player_dir = MAIN / "kotlin/com/music/echo/ui/player"
        player = (player_dir / "Player.kt").read_text()
        badge = (player_dir / "PlayerSourceBadge.kt").read_text()
        self.assertIn("playerSourceBadge(playbackOrigins[mediaMetadata.id], isCasting)", player)
        self.assertIn("PlayerSourceBadge.LOCAL -> stringResource(R.string.filter_local)", player)
        self.assertIn("origin == PlaybackOrigin.DEVICE || origin == PlaybackOrigin.FT_DOWNLOAD", badge)
        self.assertNotIn('"Streaming / cache"', player)
        self.assertEqual(ET.parse(MAIN / "res/values/strings.xml").find("string[@name='filter_local']").text, "Local")
        # The duplicated always-on quality line is gone; Echo's own codec box is the single
        # quality indicator, on by default, reading the format the player really decodes.
        self.assertNotIn("playerDetailsText(", player)
        self.assertNotIn("playerDetailsText", badge)
        self.assertIn(
            "rememberPreference(echo.music.iad1tya.constants.ShowCodecOnPlayerKey, true)", player
        )
        settings = (MAIN / "kotlin/com/music/echo/ui/screens/settings/AppearanceSettings.kt").read_text()
        self.assertIn("ShowCodecOnPlayerKey, defaultValue = true", settings)

    def test_font_is_redistributable(self):
        self.assertFalse((MAIN / "res/font/google_sans_flex.ttf").exists())
        self.assertTrue((MAIN / "res/font/sans_flex.ttf").is_file())
        self.assertIn("SIL OPEN FONT LICENSE", (ROOT / "third-party/fonts/Google-Sans-Flex-OFL.txt").read_text())
        self.assertNotIn("R.font.google_sans_flex", (MAIN / "kotlin/com/music/echo/ui/theme/Type.kt").read_text())

    def test_no_android_auto_discovery_but_phone_media_remains(self):
        manifest = ET.parse(MAIN / "AndroidManifest.xml").getroot()
        names = [el.get(ANDROID + "name", "") for el in manifest.iter()]
        self.assertNotIn("com.google.android.gms.car.application", names)
        self.assertNotIn("android.hardware.type.automotive", names)
        self.assertNotIn("android.media.browse.MediaBrowserService", names)
        self.assertNotIn("androidx.media3.session.MediaLibraryService", names)
        self.assertIn("androidx.media3.session.MediaSessionService", names)
        self.assertFalse((MAIN / "res/xml/automotive_app_desc.xml").exists())
        settings = (MAIN / "kotlin/com/music/echo/ui/screens/settings/PlayerSettings.kt").read_text()
        self.assertNotIn("autoplay_on_automotive_connect", settings)
        callback = (MAIN / "kotlin/com/music/echo/playback/MediaLibrarySessionCallback.kt").read_text()
        self.assertIn('controller.packageName == "com.google.android.projection.gearhead"', callback)
        self.assertIn('return MediaSession.ConnectionResult.reject()', callback)

    def test_youtube_login_and_sync_are_retained(self):
        nav = (MAIN / "kotlin/com/music/echo/ui/screens/NavigationBuilder.kt").read_text()
        login = (MAIN / "kotlin/com/music/echo/ui/screens/LoginScreen.kt").read_text()
        settings = (MAIN / "kotlin/com/music/echo/ui/screens/settings/AccountSettingsScreen.kt").read_text()
        self.assertIn('composable("login") { LoginScreen(navController) }', nav)
        self.assertIn('https://accounts.google.com/ServiceLogin?', login)
        self.assertIn('YouTube.useLoginForBrowse', settings)
        self.assertIn('host == "music.youtube.com"', login)
        self.assertIn("val host = url?.let(Uri::parse)?.host?.lowercase().orEmpty()", login)
        self.assertNotIn('url?.startsWith("https://music.youtube.com")', login)

    def test_updates_are_ft_owned_and_verified_before_install(self):
        """In-app updating may only offer packages it can prove are FT Music's own."""
        update = (MAIN / "kotlin/com/music/echo/ui/screens/settings/UpdateSettings.kt").read_text()
        nav = (MAIN / "kotlin/com/music/echo/ui/screens/NavigationBuilder.kt").read_text()
        activity = (MAIN / "kotlin/com/music/echo/MainActivity.kt").read_text()
        updater_dir = MAIN / "kotlin/com/music/echo/echomusic/updater"
        screen = (updater_dir / "echomusicupdater.kt").read_text()
        source = (updater_dir / "UpdateReleaseSource.kt").read_text()
        verify = (updater_dir / "UpdateVerification.kt").read_text()
        worker = (updater_dir / "downloadmanager/UpdateDownloadWorker.kt").read_text()
        notifications = (updater_dir / "downloadmanager/downloadnotificationmanager.kt").read_text()

        # Still FT Music's own releases, and never the upstream update service.
        self.assertIn("https://github.com/$FT_MUSIC_REPO/releases", source)
        self.assertIn("FT_MUSIC_RELEASES_URL", update)
        # MainActivity keeps an unrelated deep-link host check from upstream, so the updater
        # sources are the ones held to this.
        for text in (update, screen, source, verify, worker, notifications):
            self.assertNotIn("echomusic.fun", text)

        # The screen that downloads and installs is reachable, not orphaned.
        self.assertIn('composable("update") { UpdateScreen(navController) }', nav)
        self.assertIn('navController.navigate("update")', update)

        # Looking for an update on its own is opt-in, and never downloads anything.
        self.assertIn("getBoolean(KEY_AUTO_UPDATE_CHECK, false)", screen)
        self.assertIn("isAutomaticUpdateCheckDue(context)", activity)
        # Checking in the background is gated on the notification setting, which is also the
        # setting the user can see and turn off.
        notify = (updater_dir / "UpdateNotification.kt").read_text()
        self.assertIn("getBoolean(KEY_UPDATE_NOTIFICATIONS, true)", screen)
        self.assertIn("if (!getUpdateNotificationsSetting(context)) return false", notify)
        self.assertIn("if (!echo.music.iad1tya.echomusic.updater.isAutomaticUpdateCheckDue(context))", activity)

        # The package comes from the release's own asset list, chosen for this device, and its
        # checksum comes from the published SHA256SUMS.txt. No URL is ever assembled by hand.
        self.assertIn("Build.SUPPORTED_ABIS.toList()", screen)
        self.assertIn("fun chooseApkAsset(", verify)
        self.assertIn("-universal.apk", verify)
        self.assertIn('const val CHECKSUM_ASSET_NAME = "SHA256SUMS.txt"', verify)
        self.assertNotIn("FT-Music-${currentStatus.version}.apk", screen)

        # Nothing reaches the installer without both proofs.
        self.assertIn("PINNED_SIGNING_CERT_SHA256", verify)
        for state in ("FT_MUSIC", "DIFFERENT", "UNREADABLE"):
            self.assertIn(state, verify)
        # Android 9 and 10 collect an archive's certificates only when the deprecated
        # GET_SIGNATURES flag is set, so asking with the modern flag alone would report every
        # genuine update as unverifiable on exactly the older phones most likely to need it.
        # 0x08000000 is GET_SIGNING_CERTIFICATES, 0x00000040 is GET_SIGNATURES.
        self.assertIn("0x08000000", verify)
        self.assertIn("0x00000040", verify)
        self.assertIn("ARCHIVE_SIGNING_FLAGS = 0x08000040", verify)
        self.assertIn("pinnedDigestAmong(digests) != null", verify)
        # A case-insensitive match has to hand back the canonical constant, not whatever casing the
        # device reported, so a caller comparing it literally is not quietly broken.
        self.assertIn("digests.any { PINNED_SIGNING_CERT_SHA256.equals(it, ignoreCase = true) }", verify)
        self.assertIn("if (!downloadVerified && !signatureUnreadable)", screen)
        self.assertIn("SignatureMatch.DIFFERENT ->", screen)
        self.assertIn("if (expectedSha256 != null)", worker)
        self.assertIn("finalFile.delete()", worker)
        self.assertIn("REASON_CHECKSUM_MISMATCH", worker)

        # Android still asks, so nothing installs silently.
        self.assertIn("canRequestPackageInstalls()", screen)
        self.assertIn("ContextCompat.startActivity(context, installIntent, null)", screen)

        # A notification is never a shortcut past those checks: it opens the screen that does them.
        self.assertNotIn("application/vnd.android.package-archive", notifications)
        self.assertEqual(notifications.count("EXTRA_OPEN_UPDATE_SCREEN"), 2)
        self.assertIn("handleUpdateScreenIntent(activeIntent, navController)", activity)
        self.assertIn('navController.navigate("update") { launchSingleTop = true }', activity)

        # A package already on disk is offered again only after being proved a second time, and a
        # package for a release the user has moved past is deleted rather than left in storage.
        self.assertIn("fun findVerifiedDownload", screen)
        self.assertIn("matchesPublishedChecksum(file, apk.sha256)", screen)
        self.assertIn("checkApkSignature(context, file) == SignatureMatch.DIFFERENT", screen)
        self.assertIn("clearStaleUpdateApks(context, BuildConfig.VERSION_NAME)", activity)

        # The pinned certificate is the one the release pipeline signs with.
        pinned = (ROOT / "signing-cert-sha256.txt").read_text().strip()
        self.assertIn(pinned, verify)

    def test_local_file_deletion_requires_confirmation_and_targets_only_local_rows(self):
        menu = (MAIN / "kotlin/com/music/echo/ui/menu/SongMenu.kt").read_text()
        dialog = (MAIN / "kotlin/com/music/echo/ui/component/LocalAudioDeleteDialog.kt").read_text()
        deletion = (MAIN / "kotlin/com/music/echo/localmedia/LocalAudioFileDeletion.kt").read_text()
        dao = (ROOT / "core/src/main/kotlin/echo/music/iad1tya/db/DatabaseDao.kt").read_text()
        activity = (MAIN / "kotlin/com/music/echo/MainActivity.kt").read_text()
        controller = (MAIN / "kotlin/com/music/echo/ui/component/LocalAudioDeletionViewModel.kt").read_text()
        self.assertIn("if (song.song.isLocal)", menu)
        self.assertIn("localAudioDeletion.request(song)", menu)
        self.assertIn("LocalAudioDeleteDialog(", activity)
        self.assertIn("SavedStateHandle", controller)
        self.assertIn("MediaStore.createDeleteRequest", deletion)
        self.assertIn("Environment.isExternalStorageLegacy()", deletion)
        self.assertIn("WRITE_EXTERNAL_STORAGE", dialog)
        self.assertIn("deleteLegacy(inspected.target)", deletion)
        self.assertIn("deleteLocalSongById(song.id)", dialog)
        self.assertIn("WHERE id = :songId AND isLocal = 1", dao)
        manifest = ET.parse(MAIN / "AndroidManifest.xml").getroot()
        self.assertEqual(manifest.find("application").get(ANDROID + "requestLegacyExternalStorage"), "true")
        write = next(el for el in manifest.findall("uses-permission")
                     if el.get(ANDROID + "name") == "android.permission.WRITE_EXTERNAL_STORAGE")
        self.assertEqual(write.get(ANDROID + "maxSdkVersion"), "29")

    def test_search_suggestions_pass_song_metadata_to_local_matcher(self):
        suggestions = (MAIN / "kotlin/com/music/echo/ui/screens/search/suggestions/SuggestionsViewModel.kt").read_text()
        self.assertEqual(suggestions.count('YouTubeQueue(WatchEndpoint(videoId = bestMatch.id), bestMatch.toMediaMetadata())'), 2)

    def test_device_specific_download_mappings_are_never_backed_up(self):
        store = (MAIN / "kotlin/com/music/echo/playback/SharedDownloadStore.kt").read_text()
        registry = (MAIN / "kotlin/com/music/echo/playback/DownloadSourceRegistry.kt").read_text()
        names = {"ft_shared_downloads", "ft_shared_pending_removals", "ft_download_sources"}
        for name in names:
            self.assertIn(f'getSharedPreferences("{name}"', store + registry)
        expected = {f"{name}.xml" for name in names}
        legacy = ET.parse(MAIN / "res/xml/backup_rules.xml").getroot()
        self.assertTrue(expected <= {el.get("path") for el in legacy.findall("exclude") if el.get("domain") == "sharedpref"})
        modern = ET.parse(MAIN / "res/xml/data_extraction_rules.xml").getroot()
        for section in ("cloud-backup", "device-transfer"):
            exclusions = {el.get("path") for el in modern.findall(f"{section}/exclude") if el.get("domain") == "sharedpref"}
            self.assertTrue(expected <= exclusions, section)

    def test_temporary_cache_expires_after_one_hour_but_downloads_do_not(self):
        playback = MAIN / "kotlin/com/music/echo/playback"
        expiry = (playback / "StreamingCacheExpiry.kt").read_text()
        guard = (playback / "StreamingCacheGuard.kt").read_text()
        module = " ".join((MAIN / "kotlin/com/music/echo/di/AppModule.kt").read_text().split())
        service = " ".join((playback / "MusicService.kt").read_text().split())
        settings = (MAIN / "kotlin/com/music/echo/ui/screens/settings/StorageSettings.kt").read_text()
        self.assertIn("STREAMING_CACHE_LIFETIME_MS = 60 * 60 * 1000L", expiry)
        self.assertIn("@PlayerCache private val cache: SimpleCache", expiry)
        # Expiry must never be handed the download cache.
        self.assertNotIn("DownloadCache", expiry + guard)
        self.assertIn("StreamingCacheEvictor(sizeEvictor, ages)", module)
        self.assertIn('resolve("download"), NoOpCacheEvictor(), databaseProvider', module)
        # Only the temporary player-cache data source is guarded by expiry.
        self.assertEqual(service.count("GuardedStreamingDataSource("), 1)
        self.assertIn("val temporaryCacheFactory = CacheDataSource.Factory() .setCache(playerCache)", service)
        self.assertIn(
            "GuardedStreamingDataSource( temporaryCacheFactory.createDataSource(), "
            "streamingCacheGuard, streamingCacheExpiry, )",
            service,
        )
        self.assertIn("R.string.song_cache_expiry_note", settings)
        note = ET.parse(MAIN / "res/values/echo_strings.xml").find("string[@name='song_cache_expiry_note']")
        self.assertIn("one hour", note.text)
        self.assertIn("Downloaded songs are kept", note.text)

    def test_removed_beat_matching_keeps_crossfade_and_radio_queue(self):
        service = (MAIN / "kotlin/com/music/echo/playback/MusicService.kt").read_text()
        player = (MAIN / "kotlin/com/music/echo/ui/player/Player.kt").read_text()
        settings = (MAIN / "kotlin/com/music/echo/ui/screens/settings/PlayerSettings.kt").read_text()
        self.assertNotIn("AutomixCrossfadeKey", service + settings)
        self.assertNotIn("computeAutomixPlan", service)
        self.assertIn("CrossfadeEnabledKey", service + settings)
        self.assertIn("EqualPowerCurve.calculateGains", service)
        self.assertIn("automixItems", service)
        self.assertIn("addToQueueAutomix", player)
        for menu in ("PlayerMenu.kt", "OldPlayerMenu.kt"):
            self.assertNotIn("Song DNA", (MAIN / "kotlin/com/music/echo/ui/menu" / menu).read_text())

    def test_every_download_tap_offers_formats_before_queueing(self):
        playback = MAIN / "kotlin/com/music/echo/playback"
        util = (playback / "DownloadUtil.kt").read_text()
        chooser = (playback / "DownloadChooser.kt").read_text()
        discovery = (playback / "DownloadOptionDiscovery.kt").read_text()
        activity = (MAIN / "kotlin/com/music/echo/MainActivity.kt").read_text()
        # One queueing path: no screen or service builds a download request any more.
        offenders = [
            str(path.relative_to(MAIN))
            for path in (MAIN / "kotlin").rglob("*.kt")
            if "sendAddDownload" in path.read_text() and path.name != "DownloadUtil.kt"
        ]
        self.assertEqual([], offenders)
        # Every download entry point asks through the chooser instead.
        entry_points = [
            path for path in (MAIN / "kotlin").rglob("*.kt")
            if re.search(r"(downloadChooser|chooser)\.request\(", path.read_text())
        ]
        self.assertGreaterEqual(len(entry_points), 19)
        for path in entry_points:
            source = path.read_text()
            self.assertTrue(
                "import echo.music.iad1tya.LocalDownloadChooser" in source
                or "chooser: DownloadChooserController" in source,
                str(path.relative_to(MAIN)),
            )
        # Menus are bottom-sheet windows, so they close and the chooser is the only dialog shown.
        for path in entry_points:
            relative = str(path.relative_to(MAIN))
            if "ui/menu/" not in relative and "ui/screens/playlist/" not in relative:
                continue
            lines = path.read_text().split("\n")
            for index, line in enumerate(lines):
                if not re.search(r"(downloadChooser|chooser)\.request\(", line):
                    continue
                following = "\n".join(lines[index + 1:index + 4])
                self.assertTrue(
                    "onDismiss()" in following
                    or "menuState.dismiss()" in following
                    or "clearAction()" in following,
                    f"{relative}:{index + 1}",
                )
        # The dialog is hosted once, next to the other playback prompts.
        self.assertIn("LocalDownloadChooser provides downloadChooser", activity)
        self.assertIn("DownloadChooserDialog(downloadChooser)", activity)
        self.assertIn("@Inject lateinit var downloadChooser: DownloadChooserController", activity)
        # Opening the chooser is read-only: no queueing and no source lock during discovery.
        self.assertNotIn("sendAddDownload", discovery + chooser)
        self.assertNotIn("qualityFor", discovery + chooser)
        # The chosen format is locked before the request reaches the download service.
        self.assertLess(util.index("sourceRegistry.qualityFor(id, quality)"), util.index("sendAddDownload(request)"))
        # A whole batch asks once, using the first song's real options.
        self.assertEqual(1, chooser.count("queue.discover(items.first().id)"))
        # Automatic downloads keep following the saved setting.
        self.assertIn("downloadUtil.enqueueDownload(song.id, song.title, quality)", (playback / "MusicService.kt").read_text())
        # A device file has no YouTube formats, so it is copied as the old button did.
        self.assertIn("pending.partition { queue.isLocalMedia(it.id) }", chooser)
        self.assertIn("queue.enqueue(local, queue.savedQuality())", chooser)
        self.assertIn("override fun isLocalMedia(id: String): Boolean = id.isLocalMediaId()", util)
        self.assertIn("override fun savedQuality(): DownloadQuality = downloadQuality.canonical()", util)

    def test_download_chooser_reports_only_real_formats_and_sizes(self):
        playback = MAIN / "kotlin/com/music/echo/playback"
        dialog = (MAIN / "kotlin/com/music/echo/ui/component/DownloadChooserDialog.kt").read_text()
        chooser = (playback / "DownloadChooser.kt").read_text()
        strings = ET.parse(MAIN / "res/values/strings.xml").getroot()
        values = {element.get("name"): "".join(element.itertext()) for element in strings}
        for name in (
            "ft_download_chooser_title",
            "ft_download_chooser_title_multiple",
            "ft_download_chooser_loading",
            "ft_download_chooser_suggested",
            "ft_download_chooser_size_unknown",
            "ft_download_chooser_multiple_note",
            "ft_download_chooser_unavailable",
            "ft_download_chooser_locked_note",
            "ft_download_chooser_no_options",
            "ft_download_chooser_lookup_failed",
            "ft_download_queue_failed",
        ):
            self.assertIn(name, values)
            self.assertIn("R.string." + name, dialog + chooser + (playback / "DownloadUtil.kt").read_text(), name)
        # Nothing is promised to be lossless, and no format is invented.
        self.assertNotRegex(dialog + chooser, re.compile(r"(?i)flac|lossless"))
        # An unknown size stays unknown instead of being estimated.
        self.assertIn("?: unknownSize", dialog)
        self.assertEqual(values["ft_download_chooser_size_unknown"], "Size unknown")
        # No file-size ceiling: large formats are offered like any other.
        self.assertNotRegex(dialog + chooser, re.compile(r"15\s*(_|\*)?\s*(000|1024)|MAX_DOWNLOAD_SIZE"))
        # A missing format and a failed lookup are both reported, never silently queued.
        self.assertIn("DownloadChooserFailure.NO_AUDIO_FORMAT", dialog + chooser)
        self.assertIn("DownloadChooserFailure.LOOKUP_FAILED", dialog + chooser)
        self.assertIn("Nothing was queued", values["ft_download_chooser_no_options"])
        self.assertIn("Nothing was queued", values["ft_download_chooser_lookup_failed"])
        # YouTube High is the suggested choice.
        self.assertIn("quality == DownloadQuality.HIGH", (playback / "DownloadOptionDiscovery.kt").read_text())
        self.assertIn("option.isRecommended", dialog)

    def test_cached_songs_are_never_reported_as_downloaded(self):
        playback = MAIN / "kotlin/com/music/echo/playback"
        util = (playback / "DownloadUtil.kt").read_text()
        service = " ".join((playback / "MusicService.kt").read_text().split())
        cached = (MAIN / "kotlin/com/music/echo/viewmodels/CachePlaylistViewModel.kt").read_text()
        dao = (ROOT / "core/src/main/kotlin/echo/music/iad1tya/db/DatabaseDao.kt").read_text()
        # Streaming writes only to the temporary cache; the download cache is read-only there.
        self.assertIn(".setCache(downloadCache)", service)
        self.assertIn(".setCacheWriteDataSinkFactory(null)", service)
        self.assertIn(".setCache(playerCache)", service)
        # The Cached list is what is left after real downloads are removed from it.
        self.assertIn("cachedIds.subtract(downloadedIds)", cached)
        # The stored flag is reconciled against the live download list on start.
        self.assertIn('@Query("SELECT id FROM song WHERE isDownloaded = 1")', dao)
        self.assertIn("fun downloadedSongIds(): List<String>", dao)
        self.assertIn("reconcileStaleDownloadedFlags()", util)
        self.assertIn(
            "filterNot { id -> downloads.value[id]?.state == Download.STATE_COMPLETED }", util
        )
        # Only a completed download ever sets the flag the Downloaded lists read.
        self.assertIn("current?.state == Download.STATE_COMPLETED", util)

    def test_downloads_keep_their_real_container_and_mp3_stays_on_demand(self):
        playback = MAIN / "kotlin/com/music/echo/playback"
        store = (playback / "SharedDownloadStore.kt").read_text()
        names = (playback / "SharedDownloadNames.kt").read_text()
        exporter = (playback / "AudioExportService.kt").read_text()
        menus = (MAIN / "kotlin/com/music/echo/ui/menu/SongMenu.kt").read_text()
        # Publishing copies the downloaded bytes; it never re-encodes them.
        self.assertNotIn("FFmpeg", store)
        self.assertNotIn("libmp3lame", store)
        self.assertIn("SharedDownloadNames.extension(mime)", store)
        self.assertIn('"audio/webm", "video/webm" -> "webm"', names)
        self.assertIn('"audio/mp4", "audio/x-m4a", "video/mp4" -> "m4a"', names)
        # MP3 remains an explicit, separate export action.
        self.assertIn("libmp3lame", exporter)
        self.assertIn("enableExportAsMp3", menus)


    def test_local_song_info_edits_the_file_without_reencoding_audio(self):
        localmedia = MAIN / "kotlin/com/music/echo/localmedia"
        tags = (localmedia / "AudioTagEdit.kt").read_text()
        writer = (localmedia / "AudioTagWriter.kt").read_text()
        editor = (localmedia / "LocalSongInfoEditor.kt").read_text()
        # Retagging copies streams; it never decodes or re-encodes the audio.
        self.assertIn('"-map", "0:a:0",', tags)
        self.assertIn('"-c:a", "copy",', tags)
        self.assertIn('"-disposition:v", "attached_pic",', tags)
        self.assertIn('listOf("-y", "-i", input, "-map", "0", "-c", "copy")', tags)
        self.assertNotIn("libmp3lame", tags)
        self.assertNotIn("-b:a", tags)
        # Only containers ffmpeg can really mux a picture into claim to support a cover.
        self.assertIn("MP3(true)", tags)
        self.assertIn("MP4(true)", tags)
        self.assertIn("FLAC(true)", tags)
        self.assertIn("OGG(false)", tags)
        self.assertIn("WAV(false)", tags)
        self.assertIn("MATROSKA(false)", tags)
        # The rewritten file is checked before it replaces anything, and the descriptor is truncated
        # so no stale tail survives a shorter write.
        self.assertIn("private fun verify(", writer)
        self.assertIn("sink.channel.truncate(0)", writer)
        self.assertIn("data class Source(val file: File, val isTheUsersFile: Boolean)", writer)
        self.assertIn("if (source.isTheUsersFile && original.canWrite())", writer)
        # MediaStore and FT Music's own library are refreshed from the file that was written.
        self.assertIn("MediaScannerConnection.scanFile", writer)
        self.assertIn("database.withTransaction", writer)
        self.assertIn("deleteSongArtistMaps(songId)", writer)
        # A container that cannot hold a cover drops it rather than pretending to write one.
        self.assertIn("if (container.supportsCover) coverBytes else null", editor)

    def test_ffmpeg_gets_an_argument_array_so_quotes_cannot_mangle_tags(self):
        """Tags must reach ffmpeg as argv, never as a hand-escaped command string.

        FFmpegKit.execute(String) splits the string itself with
        FFmpegKitConfig.parseArguments, which reads ' as a quote delimiter and does not implement
        the POSIX '\'' idiom. Escaping a value for that parser left a literal backslash in front of
        every apostrophe, so "Don't Stop Me Now" was written into the file as "Don\'t Stop Me Now".
        Passing an argument array puts no parser between FT Music and ffmpeg. Upstream fixed the same
        bug in AudioExportService in its security-audit commit 10ecaef1; FT Music fixes both of its
        ffmpeg call sites.
        """
        tags = (MAIN / "kotlin/com/music/echo/localmedia/AudioTagEdit.kt").read_text()
        writer = (MAIN / "kotlin/com/music/echo/localmedia/AudioTagWriter.kt").read_text()
        exporter = (MAIN / "kotlin/com/music/echo/playback/AudioExportService.kt").read_text()

        self.assertIn("internal fun buildTagArguments(", tags)
        self.assertIn("private fun buildFfmpegArguments(", exporter)
        self.assertIn("FFmpegKit.executeWithArgumentsAsync(arguments.toTypedArray())", writer)
        self.assertIn("FFmpegKit.executeWithArgumentsAsync(arguments.toTypedArray())", exporter)
        for text in (tags, writer, exporter):
            # The escaping helper is gone, and nothing calls the string-parsing entry point.
            self.assertNotIn("ffmpegEscape", text)
            self.assertNotIn("FFmpegKit.executeAsync(", text)
        # A tag is one whole argument, so a quote or apostrophe inside it cannot move a boundary.
        self.assertIn('metadata += listOf("-metadata", "title=${edit.title}")', tags)
        self.assertIn('"-metadata", "title=$title"', exporter)

        # Proven end to end on a real file, not only in the shape of the arguments: the instrumented
        # suite writes an apostrophe-bearing title and reads the bytes back out.
        instrumented = (
            APP / "src/androidTest/kotlin/echo/music/iad1tya/localmedia/AudioTagWriterInstrumentedTest.kt"
        ).read_text()
        self.assertIn("fun apostrophesLandInTheTagsWithoutEscapingCharacters", instrumented)
        self.assertIn("val title = \"Don't Stop Me Now\"", instrumented)
        self.assertIn(r"tags.values.none { '\\' in it }", instrumented)

    def test_edit_info_reports_every_refusal_and_never_writes_before_apply(self):
        localmedia = MAIN / "kotlin/com/music/echo/localmedia"
        ui = MAIN / "kotlin/com/music/echo/ui/component"
        menu = (MAIN / "kotlin/com/music/echo/ui/menu/SongMenu.kt").read_text()
        activity = (MAIN / "kotlin/com/music/echo/MainActivity.kt").read_text()
        dialog = (ui / "LocalSongInfoDialog.kt").read_text()
        viewmodel = (ui / "LocalSongInfoViewModel.kt").read_text()
        search = (localmedia / "TagSearchSource.kt").read_text()
        strings = (MAIN / "res/values/echo_strings.xml").read_text()
        # A local song's Edit entry writes into its file; online songs keep the database-only edit.
        self.assertIn("localSongInfo.request(song)", menu)
        self.assertIn("R.string.ft_edit_info_title else R.string.edit", menu)
        self.assertIn("LocalSongInfo provides localSongInfo", activity)
        self.assertIn("LocalSongInfoDialog(onDismiss = localSongInfo::clear)", activity)
        # Suggestions come from a real YouTube Music song search the user accepts one at a time.
        self.assertIn("YouTube.SearchFilter.FILTER_SONG", search)
        self.assertIn("fun acceptResult(result: TagSearchResult)", viewmodel)
        self.assertIn("fun apply()", viewmodel)
        # Android's own permission prompt is launched, and refusing it is reported.
        self.assertIn("StartIntentSenderForResult", dialog)
        self.assertIn("viewModel.retryAfterPermission()", dialog)
        self.assertIn("viewModel.permissionRefused()", dialog)
        # Every refusal has a message of its own.
        for failure in (
            "UNSUPPORTED_FORMAT", "PERMISSION_DENIED", "NO_FILE", "WRITE_FAILED", "VERIFY_FAILED",
        ):
            self.assertIn(f"AudioTagEditFailure.{failure} ->", dialog)
        for name in (
            "ft_edit_info_failed_format", "ft_edit_info_failed_permission", "ft_edit_info_failed_nofile",
            "ft_edit_info_failed_write", "ft_edit_info_failed_verify", "ft_edit_info_cover_unsupported",
            "ft_edit_info_audio_note", "ft_edit_info_saved", "ft_edit_info_search_hint",
        ):
            self.assertIn(f'<string name="{name}">', strings)

    def test_sign_in_does_not_kill_the_app_or_trust_a_lookalike_host(self):
        """Google sign-in has to work in an embedded WebView without tearing the app down.

        Three things were wrong and all three came from upstream's own v1.4.6 fix, which FT Music
        takes with one tightening: a successful sign-in used to relaunch the activity and call
        Runtime.getRuntime().exit(0), which killed playback and every in-memory queue; Google's
        two-factor step stalled because the user agent advertised an embedded WebView; and the sign-in
        cookie was dropped as third-party. Upstream's host allowlist is an unanchored pattern that
        also accepts google.com.attacker.example, so FT Music matches registrable-domain suffixes
        instead.
        """
        login_file = (MAIN / "kotlin/com/music/echo/ui/screens/LoginScreen.kt").read_text()
        # Judged on the code: the KDoc names the process-killing call it replaced, and a comment
        # describing a removed bug must not read as the bug still being there.
        login = re.sub(r"/[*].*?[*]/", "", login_file, flags=re.S)
        hosts = (MAIN / "kotlin/com/music/echo/ui/screens/LoginHosts.kt").read_text()
        strings = (MAIN / "res/values/strings.xml").read_text()

        # Signing in navigates back; it does not kill the process or relaunch the activity.
        self.assertNotIn("Runtime.getRuntime().exit", login)
        self.assertNotIn("getLaunchIntentForPackage", login)
        self.assertIn("if (!navController.navigateUp()) navController.backToMain()", login)

        # Google's two-factor step rejects a user agent that says this is an embedded WebView.
        self.assertIn('.replace("; wv", "")', login)
        self.assertIn("VERSION_TOKEN_REGEX", login)
        self.assertIn('Regex("Version/', login)
        # The pages themselves need these, and the sign-in cookie is third-party to them.
        for setting in (
            "domStorageEnabled = true",
            "databaseEnabled = true",
            "setSupportMultipleWindows(true)",
            "javaScriptCanOpenWindowsAutomatically = true",
            "cookieManager.setAcceptThirdPartyCookies(this, true)",
            # A WebView holding Google credentials has no business reading local files.
            "allowFileAccess = false",
            "allowContentAccess = false",
        ):
            self.assertIn(setting, login)
        # Google opens recovery and help links in a new window; without this the flow dead-ends.
        self.assertIn("override fun onCreateWindow(", login)

        # The allowlist is suffix-based, not a pattern that matches a trusted name anywhere.
        self.assertNotIn("ALLOWED_LOGIN_HOSTS_REGEX", login + hosts)
        self.assertIn('normalized.endsWith(".$it")', hosts)
        self.assertIn('"google.com",', hosts)
        # Pure Kotlin, so the boundary is testable on the JVM without a device.
        self.assertNotIn("import android", hosts)
        self.assertNotIn("import androidx", hosts)

        # Both outcomes are reported to the user, and neither is hardcoded English.
        self.assertIn('name="logged_in_as"', strings)
        self.assertIn('name="login_unverified"', strings)
        self.assertIn("R.string.logged_in_as", login)
        self.assertIn("R.string.login_unverified", login)
        # No upstream branding in the sign-in flow.
        self.assertNotIn("Echo", login + hosts)

    def test_switching_accounts_does_not_kill_the_app(self):
        """Choosing another saved account may not stop playback or destroy the queue.

        The app already watches the preferences this writes: App.observeSettingsChanges collects the
        cookie, visitor data and data sync id onto the live YouTube session, and HomeViewModel
        collects the cookie to clear the previous account's carousels and playlists and reload them,
        discarding results that came back under the old cookie. Logout has always worked through
        those same collectors without a restart, so switching did not need one either - it relaunched
        the activity and killed the process anyway.
        """
        vm_file = (MAIN / "kotlin/com/music/echo/viewmodels/AccountSettingsViewModel.kt").read_text()
        # Judged on the code, so the KDoc explaining what was removed cannot read as still there.
        vm = re.sub(r"/[*].*?[*]/", "", vm_file, flags=re.S)
        screen = (MAIN / "kotlin/com/music/echo/ui/screens/settings/AccountSettingsScreen.kt").read_text()
        strings = (MAIN / "res/values/strings.xml").read_text()

        self.assertIn("fun switchAccount(", vm)
        self.assertNotIn("saveTokenAndRestart", vm + screen)
        self.assertNotIn("Runtime.getRuntime().exit", vm)
        self.assertNotIn("getLaunchIntentForPackage", vm)
        self.assertNotIn("import android.content.Intent", vm_file)

        # Every preference the collectors watch is still written, or sync would silently stop.
        for key in (
            "InnerTubeCookieKey", "VisitorDataKey", "DataSyncIdKey",
            "AccountNameKey", "AccountEmailKey", "AccountChannelHandleKey",
        ):
            self.assertIn(f"settings[{key}] =", vm)
        # Nothing restarts to show the switch happened, so the user is told directly.
        self.assertIn("R.string.account_switched", vm)

        # Both call sites moved over: the saved-account list and the pasted-token advanced login.
        self.assertEqual(2, screen.count("accountSettingsViewModel.switchAccount("))
        # The chooser's own labels are translatable rather than hardcoded English.
        for name, use in (
            ("switch_accounts", screen), ("remove_account", screen),
            ("add_another_account", screen), ("account_switched", vm),
        ):
            self.assertIn(f'name="{name}"', strings)
            self.assertIn(f"R.string.{name}", use)
        self.assertNotIn('title = "Switch Accounts"', screen)
        self.assertNotIn('Text("Add another account")', screen)
        self.assertNotIn('contentDescription = "Remove Account"', screen)
        # Translated where the rest of the fork is, so the chooser is not English-only.
        for loc in ("es", "fr", "fa", "tr"):
            local = (MAIN / f"res/values-{loc}/strings.xml").read_text()
            for name in ("switch_accounts", "remove_account", "add_another_account", "account_switched"):
                self.assertIn(f'name="{name}"', local)

    def test_opus_downloads_are_republished_as_audio_not_video(self):
        playback = APP / "src/main/kotlin/com/music/echo/playback"
        store = (playback / "SharedDownloadStore.kt").read_text()
        republisher = (playback / "OpusRepublisher.kt").read_text()
        service = (playback / "MusicService.kt").read_text()
        downloads = (playback / "DownloadUtil.kt").read_text()
        player = (APP / "src/main/kotlin/com/music/echo/utils/YTPlayerUtils.kt").read_text()
        # The publish path remuxes Opus/WebM into Ogg instead of leaving a video-typed file.
        self.assertIn("SharedDownloadNames.isWebmAudio(mime)", store)
        self.assertIn("OpusRepublisher.remux(input, output)", store)
        self.assertIn("SharedDownloadNames.OPUS_EXTENSION", store)
        self.assertIn("SharedDownloadNames.OPUS_MIME_TYPE", store)
        # A stream copy, handed over as an argument array: never transcoded, never shell-parsed.
        self.assertIn('listOf("-hide_banner", "-i", input, "-c", "copy", output)', republisher)
        self.assertIn("executeWithArgumentsAsync", republisher)
        self.assertNotIn("FFmpegKit.execute(", republisher)
        # The badge can no longer be fed a made-up bitrate for replayed or addon streams.
        self.assertNotIn("bitrate = 160000", service)
        self.assertNotIn("bitrate = if (flac) 1411000 else 320000", service)
        # The download date is stamped on completion, atomically, even without a song row.
        self.assertNotIn("dateDownload = existing.dateDownload ?: now", downloads)
        self.assertIn("if (rowId == -1L) database.updateDownloadedInfo(id, true, date)", downloads)
        # No listener is capped below the best rung YouTube will serve.
        self.assertNotIn("coerceAtMost(160)", player)

    def test_community_web_icons_are_wired_like_the_other_alternates(self):
        manifest = (MAIN / "AndroidManifest.xml").read_text()
        icons = (MAIN / "kotlin/com/music/echo/utils/IconUtils.kt").read_text()
        screen = (MAIN / "kotlin/com/music/echo/ui/screens/settings/AppIconSettingsScreen.kt").read_text()
        densities = (("ldpi", 36), ("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192))
        for name, alias, enum in (
            ("web_note_icon", "MainActivityWebNote", "WEB_NOTE(18)"),
            ("web_badge_icon", "MainActivityWebBadge", "WEB_BADGE(19)"),
            ("web_cocoa_icon", "MainActivityWebCocoa", "WEB_COCOA(20)"),
        ):
            self.assertIn(f'android:name=".{alias}"', manifest)
            self.assertIn(f'android:icon="@mipmap/{name}"', manifest)
            block = manifest.split(f'android:name=".{alias}"')[1].split("</activity-alias>")[0]
            self.assertIn('android:enabled="false"', block)
            self.assertIn(f'ComponentName(context, "echo.music.iad1tya.{alias}")', icons)
            self.assertIn(enum, icons)
            self.assertIn(f"R.mipmap.{name}", screen)
            for density, _ in densities:
                self.assertTrue((MAIN / f"res/mipmap-{density}/{name}.png").is_file(), density)
                self.assertTrue((MAIN / f"res/mipmap-{density}/{name}_round.png").is_file(), density)
            for density in ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
                self.assertTrue((MAIN / f"res/mipmap-{density}/{name}_foreground.png").is_file(), density)
            for suffix in ("", "_round"):
                adaptive = (MAIN / f"res/mipmap-anydpi-v26/{name}{suffix}.xml").read_text()
                self.assertIn(f"@color/{name}_background", adaptive)
                self.assertIn(f"@mipmap/{name}_foreground", adaptive)
        # The community web lines mark is the default icon: application tag, default alias and
        # every surface that shows "the app icon" must point at it; the web note stays selectable.
        app_block = manifest.split("<application")[1].split(">")[0]
        self.assertIn('android:icon="@mipmap/web_arcs_icon"', app_block)
        default_block = manifest.split('android:name=".MainActivityAlias"')[1].split("</activity-alias>")[0]
        self.assertIn('android:icon="@mipmap/web_arcs_icon"', default_block)
        welcome = (MAIN / "kotlin/com/music/echo/ui/screens/WelcomeDialog.kt").read_text()
        self.assertIn("R.mipmap.web_arcs_icon", welcome)
        self.assertIn("R.mipmap.web_note_icon", screen)
        for density in ("ldpi", "mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
            self.assertTrue((MAIN / f"res/mipmap-{density}/web_arcs_icon.png").is_file(), density)
            self.assertTrue((MAIN / f"res/mipmap-{density}/web_arcs_icon_round.png").is_file(), density)

    def test_playback_artwork_is_requested_at_full_size(self):
        # Database rows may hold small thumbnail variants; everything that plays a song
        # (player, notification, lock screen, widgets) must still ask for the large one.
        mappers = (ROOT / "core/src/main/kotlin/echo/music/iad1tya/models/MediaMetadataMappers.kt").read_text()
        self.assertIn("song.thumbnailUrl?.resize(1200, 1200)", mappers)
        resize = (ROOT / "core/src/main/kotlin/echo/music/iad1tya/ui/utils/YouTubeUtils.kt").read_text()
        self.assertIn("1200", resize)

    def test_welcome_card_is_spidey_themed_and_translatable(self):
        welcome = (MAIN / "kotlin/com/music/echo/ui/screens/WelcomeDialog.kt").read_text()
        strings = (MAIN / "res/values/strings.xml").read_text()
        # The premium minimal card: web line art, the community mark, translatable copy.
        self.assertIn("SpiderWebCorner", welcome)
        self.assertIn("R.mipmap.web_arcs_icon", welcome)
        for name in ("welcome_title", "welcome_tagline", "welcome_get_started"):
            self.assertIn(f"R.string.{name}", welcome)
            self.assertIn(f'name="{name}"', strings)
        self.assertNotIn('"Welcome to FT Music"', welcome)

    def test_youtube_video_canvas_is_the_last_resort_backdrop(self):
        # Echo's YouTube video canvas: when no Apple/Tidal/Echo animation exists, a
        # muted 5-second clip of the official music video becomes the backdrop.
        provider = (MAIN / "kotlin/com/music/echo/canvas/YouTubeVideoCanvasProvider.kt").read_text()
        self.assertIn("object YouTubeVideoCanvasProvider", provider)
        self.assertIn("fun getCanvasForVideo", provider)
        self.assertIn("NewPipeExtractor.getVideoUrlAndDuration", provider)

        artwork = (ROOT / "canvas/src/main/kotlin/com/music/echo/canvas/CanvasArtwork.kt").read_text()
        self.assertIn("clipStartMs", artwork)
        self.assertIn("clipEndMs", artwork)

        player = (MAIN / "kotlin/com/music/echo/ui/player/CanvasArtworkPlayer.kt").read_text()
        self.assertIn("setClippingConfiguration", player)
        self.assertIn("updateTextureTransform", player)
        self.assertIn("InnerTubeXResolver.headersFor", player)

        thumb = (MAIN / "kotlin/com/music/echo/ui/player/Thumbnail.kt").read_text()
        self.assertIn("YouTubeVideoCanvasProvider.getCanvasForVideo", thumb)
        self.assertIn("clipStartMs = artwork.clipStartMs", thumb)
        self.assertIn("clipEndMs = artwork.clipEndMs", thumb)

    def test_manual_canvas_loads_album_artwork_and_spotify_canvases(self):
        manual = (MAIN / "kotlin/com/music/echo/ui/player/ManualCanvas.kt").read_text()
        album = (MAIN / "kotlin/com/music/echo/ui/screens/CanvasAlbum.kt").read_text()
        album_screen = (MAIN / "kotlin/com/music/echo/ui/screens/AlbumScreen.kt").read_text()
        spotify = (MAIN / "kotlin/com/music/echo/spotify/Spotify.kt").read_text()
        spotify_hashes = (MAIN / "kotlin/com/music/echo/spotify/SpotifyHashProvider.kt").read_text()
        thumbnail = (MAIN / "kotlin/com/music/echo/ui/player/Thumbnail.kt").read_text()

        # Manual loading must query album-level motion art as well as track-level results.
        self.assertIn("AppleMusicCanvasProvider.getByAlbumArtist", manual)
        self.assertIn("TidalCanvasProvider.getByAlbumArtist", manual)
        self.assertIn("YouTubeVideoCanvasProvider.getCanvasForVideo", manual)
        self.assertIn("firstSongId", album)
        self.assertIn("firstSongId = albumWithSongs?.songs?.firstOrNull()?.song?.id", album_screen)

        # Echo's Spotify Canvas endpoint is authenticated through FT's existing Spotify session.
        self.assertIn("suspend fun getCanvasForSong", spotify)
        self.assertIn('"canvas" to "575138ab27cd5c1b3e54da54d0a7cc8d85485402de26340c2145f0f6bb5e7a9f"', spotify_hashes)
        self.assertIn("Spotify.getCanvasForSong", thumbnail)

    def test_podcasts_are_removed_from_music_surfaces_and_playback(self):
        app = MAIN / "kotlin/com/music/echo"
        service = (app / "playback/MusicService.kt").read_text()
        player = (app / "ui/player/Player.kt").read_text()
        nav = (app / "ui/screens/NavigationBuilder.kt").read_text()
        library = (app / "ui/screens/library/LibraryScreen.kt").read_text()
        library_filter = (ROOT / "core/src/main/kotlin/echo/music/iad1tya/constants/LibraryFilter.kt").read_text()
        innertube_filter = (ROOT / "innertube/src/main/kotlin/com/music/innertube/models/UnsupportedMusicContent.kt").read_text()

        # The dedicated library tab, episode progress/speed/cache paths and video-player route are gone.
        self.assertNotIn("PODCASTS", library_filter)
        self.assertNotIn("filter_podcasts", library)
        self.assertNotIn("Podcast", service)
        self.assertNotIn("podcast_video", player)
        self.assertNotIn("podcast_video", nav)
        self.assertFalse((app / "ui/screens/library/LibraryPodcastsScreen.kt").exists())
        self.assertFalse((app / "viewmodels/PodcastsViewModel.kt").exists())
        self.assertFalse((app / "utils/PodcastProgress.kt").exists())
        self.assertFalse((app / "playback/PodcastStreamPolicy.kt").exists())
        self.assertFalse((app / "ui/screens/podcast/PodcastVideoScreen.kt").exists())
        self.assertFalse((app / "podcast/PodcastVideoProvider.kt").exists())

        # InnerTube rejects the unsupported YouTube Music media type before rendering it as music.
        self.assertIn("MUSIC_VIDEO_TYPE_PODCAST_EPISODE", innertube_filter)
        self.assertIn("isUnsupportedMusicContent", innertube_filter)
        self.assertIn("isUnsupportedMusicContent", (ROOT / "innertube/src/main/kotlin/com/music/innertube/pages/HomePage.kt").read_text())
        self.assertIn("isUnsupportedMusicContent", (ROOT / "innertube/src/main/kotlin/com/music/innertube/pages/SearchPage.kt").read_text())
        self.assertIn("musicVideoType == UNSUPPORTED_PODCAST_VIDEO_TYPE", innertube_filter)
        self.assertIn('!it.title.equals("Podcasts", ignoreCase = true)', (app / "ui/screens/HomeScreen.kt").read_text())
        self.assertNotIn("podcast", (ROOT.parent / "website/index.html").read_text().lower())

    def test_ft_wrapped_is_ft_branded(self):
        wrapped = MAIN / "kotlin/com/music/echo/ui/screens/wrapped"
        screen = (wrapped / "WrappedScreen.kt").read_text()
        share = (wrapped / "WrappedShareHelper.kt").read_text()
        self.assertIn("FT Wrapped", screen)
        self.assertIn("FT Wrapped", share)
        self.assertNotIn("Echo Wrapped", screen)
        self.assertNotIn("Echo Wrapped", share)

    def test_ft_owned_shortcut_targets(self):
        shortcuts = ET.parse(MAIN / "res/xml/shortcuts.xml").getroot()
        for item in shortcuts.findall("shortcut/intent"):
            self.assertEqual(item.get(ANDROID + "targetPackage"), "@string/ft_shortcut_target_package")
        release = ET.parse(MAIN / "res/values/ft_package.xml").find("string")
        debug = ET.parse(APP / "src/debug/res/values/ft_package.xml").find("string")
        self.assertEqual(release.text, "com.ftmusic.app")
        self.assertEqual(debug.text, "com.ftmusic.app.debug")


if __name__ == "__main__":
    unittest.main()

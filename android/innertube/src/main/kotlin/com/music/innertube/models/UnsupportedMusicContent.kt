package com.music.innertube.models

/**
 * YouTube Music can return spoken-audio shows and episodes in the same renderers as music. FT
 * Music intentionally does not support that media type, so reject it at the InnerTube boundary
 * rather than allowing it to leak into music search, home, library, or playlist results.
 */
private const val UNSUPPORTED_PODCAST_BROWSE_PREFIX = "FEmusic_podcast_"
private const val UNSUPPORTED_PODCAST_PAGE_TYPE = "MUSIC_PAGE_TYPE_PODCAST_SHOW_DETAIL_PAGE"
private const val UNSUPPORTED_PODCAST_VIDEO_TYPE = "MUSIC_VIDEO_TYPE_PODCAST_EPISODE"

internal val BrowseEndpoint.isUnsupportedMusicContent: Boolean
  get() =
    browseId.startsWith(UNSUPPORTED_PODCAST_BROWSE_PREFIX) ||
      browseEndpointContextSupportedConfigs
        ?.browseEndpointContextMusicConfig
        ?.pageType == UNSUPPORTED_PODCAST_PAGE_TYPE

internal val NavigationEndpoint.isUnsupportedMusicContent: Boolean
  get() =
    musicVideoType == UNSUPPORTED_PODCAST_VIDEO_TYPE ||
      browseEndpoint?.isUnsupportedMusicContent == true

internal val MusicResponsiveListItemRenderer.isUnsupportedMusicContent: Boolean
  get() =
    musicVideoType == UNSUPPORTED_PODCAST_VIDEO_TYPE ||
      navigationEndpoint?.browseEndpoint?.isUnsupportedMusicContent == true

internal val MusicTwoRowItemRenderer.isUnsupportedMusicContent: Boolean
  get() =
    musicVideoType == UNSUPPORTED_PODCAST_VIDEO_TYPE ||
      navigationEndpoint.browseEndpoint?.isUnsupportedMusicContent == true

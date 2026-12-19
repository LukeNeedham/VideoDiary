package com.lukeneedham.videodiary.ui.theme

import androidx.compose.ui.text.font.FontFamily

/** The typefaces of the app, each named for what it is used for. Read as `AppTheme.current.typefaces`. */
data class AppTypefaces(
    /** All text. */
    val body: FontFamily,
)

val DefaultAppTypefaces = AppTypefaces(
    body = FontFamily.Default,
)

package com.lukeneedham.videodiary.ui.theme

import androidx.compose.ui.graphics.Color

/** The colours of the app, each named for what it is used for. Read as `AppTheme.current.colors`. */
data class AppColors(
    /** Behind every page. */
    val background: Color,
    /** Cards, sheets and other raised panels. */
    val card: Color,
    val textPrimary: Color,
    /** Text and icons on the accent colour. */
    val onAccent: Color,
    /** Highlights and the main action. */
    val accent: Color,
    /** Text on the accept colour. */
    val onAccept: Color,
    /** Accepting a recording or confirming. */
    val accept: Color,
    val error: Color,
)

/** The app is dark only. */
val DarkAppColors = AppColors(
    background = AppBackground,
    card = AppSurface,
    textPrimary = Color.White,
    onAccent = Color.Black,
    accent = AccentHighlight,
    onAccept = Color.Black,
    accept = AccentAccept,
    error = Color(0xFFCF6679),
)

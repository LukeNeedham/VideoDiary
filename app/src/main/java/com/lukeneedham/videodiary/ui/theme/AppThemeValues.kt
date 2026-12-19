package com.lukeneedham.videodiary.ui.theme

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily

/** The colours and typefaces of the app, each named for what it is used for. Read as `AppTheme.current`. */
data class AppThemeValues(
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
    val fontFamily: FontFamily,
)

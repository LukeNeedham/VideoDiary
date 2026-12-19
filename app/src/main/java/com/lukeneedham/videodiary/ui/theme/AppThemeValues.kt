package com.lukeneedham.videodiary.ui.theme

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily

/** The colours and typefaces of the app. Read as `AppTheme.current`. */
data class AppThemeValues(
    val colors: Colors,
    val typefaces: Typefaces,
) {
    /** Each colour is named for what it is used for. */
    data class Colors(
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

    /** Each typeface is named for what it is used for. */
    data class Typefaces(
        /** All text. */
        val body: FontFamily,
    )
}

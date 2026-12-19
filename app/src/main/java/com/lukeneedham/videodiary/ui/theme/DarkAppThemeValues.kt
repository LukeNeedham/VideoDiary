package com.lukeneedham.videodiary.ui.theme

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily

/** The app is dark only. */
val DarkAppThemeValues = AppThemeValues(
    colors = AppThemeValues.Colors(
        background = AppBackground,
        card = AppSurface,
        textPrimary = Color.White,
        onAccent = Color.Black,
        accent = AccentHighlight,
        onAccept = Color.Black,
        accept = AccentAccept,
        error = Color(0xFFCF6679),
    ),
    typefaces = AppThemeValues.Typefaces(
        body = FontFamily.Default,
    ),
)

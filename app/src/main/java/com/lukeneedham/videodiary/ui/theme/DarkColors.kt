package com.lukeneedham.videodiary.ui.theme

import androidx.compose.ui.graphics.Color

/** The app is dark only. */
internal val DarkColors = AppThemeValues.Colors(
    background = AppBackground,
    card = AppSurface,
    text = Color.White,
    accent = AppThemeValues.Colors.Accent(
        text = Color.Black,
        background = AccentHighlight,
    ),
    accept = AppThemeValues.Colors.Accept(
        text = Color.Black,
        background = AccentAccept,
    ),
    failed = Color(0xFFCF6679),
)

package com.lukeneedham.videodiary.ui.theme

import androidx.compose.foundation.LocalIndication
import androidx.compose.foundation.text.selection.LocalTextSelectionColors
import androidx.compose.foundation.text.selection.TextSelectionColors
import androidx.compose.material.LocalContentColor
import androidx.compose.material.LocalTextStyle
import androidx.compose.material.ripple.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily

val LocalAppTheme = staticCompositionLocalOf<AppThemeValues> { error("No AppTheme provided") }

@Composable
fun AppTheme(
    content: @Composable () -> Unit
) {
    val values = AppThemeValues(
        colors = DarkColors,
        typefaces = AppThemeValues.Typefaces(body = FontFamily.Default),
    )
    val colors = values.colors
    // What Material's theme wrapper used to supply, now set from the app theme.
    // Material components still read these locals, but their colours are given explicitly.
    CompositionLocalProvider(
        LocalAppTheme provides values,
        LocalContentColor provides colors.text,
        LocalTextStyle provides TextStyle(color = colors.text, fontFamily = values.typefaces.body),
        LocalIndication provides ripple(),
        LocalTextSelectionColors provides TextSelectionColors(
            handleColor = colors.accent.background,
            backgroundColor = colors.accent.background.copy(alpha = 0.4f),
        ),
        content = content,
    )
}

object AppTheme {
    val current: AppThemeValues
        @Composable get() = LocalAppTheme.current
}

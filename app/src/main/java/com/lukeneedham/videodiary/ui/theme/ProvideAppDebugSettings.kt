package com.lukeneedham.videodiary.ui.theme

import androidx.compose.runtime.Composable
import com.lukeneedham.common.ui.DebugTheme
import com.lukeneedham.common.ui.ProvideDebugSettings

internal fun AppThemeValues.toDebugTheme() = DebugTheme(
    background = colors.background,
    onBackground = colors.textPrimary,
    surface = colors.card,
    onSurface = colors.textPrimary,
    primary = colors.accent,
    onPrimary = colors.onAccent,
    outline = colors.textPrimary.copy(alpha = 0.4f),
    error = colors.error,
    warning = colors.accept,
    fontFamily = typefaces.body,
)

/**
 * [ProvideDebugSettings] with the shared library's debug pages themed to match the app's theme.
 * Place it inside [AppTheme], since it reads the colours and font from there.
 */
@Composable
fun ProvideAppDebugSettings(content: @Composable () -> Unit) {
    ProvideDebugSettings(
        theme = AppTheme.current.toDebugTheme(),
        content = content,
    )
}

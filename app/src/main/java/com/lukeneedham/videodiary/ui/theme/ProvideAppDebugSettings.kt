package com.lukeneedham.videodiary.ui.theme

import androidx.compose.runtime.Composable
import com.lukeneedham.common.ui.DebugTheme
import com.lukeneedham.common.ui.ProvideDebugSettings

internal fun AppThemeValues.toDebugTheme() = DebugTheme(
    background = colors.background,
    onBackground = colors.text,
    surface = colors.card,
    onSurface = colors.text,
    primary = colors.accent.background,
    onPrimary = colors.accent.text,
    outline = colors.text.copy(alpha = 0.4f),
    error = colors.failed,
    warning = colors.accept.background,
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

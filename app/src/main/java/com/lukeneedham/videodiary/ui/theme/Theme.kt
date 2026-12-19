package com.lukeneedham.videodiary.ui.theme

// Only AppTheme wraps Material: NoMaterialTheme
import androidx.compose.material.MaterialTheme
import androidx.compose.material.darkColors
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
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
    CompositionLocalProvider(LocalAppTheme provides values) {
        // Material components used by the app read this; the app's own code reads AppTheme.current.
        @Suppress("NoMaterialTheme")
        MaterialTheme(
            colors = darkColors(
                primary = colors.accent,
                primaryVariant = colors.accent,
                secondary = colors.accept,
                background = colors.background,
                surface = colors.card,
                error = colors.error,
                onPrimary = colors.onAccent,
                onSecondary = colors.onAccept,
                onBackground = colors.textPrimary,
                onSurface = colors.textPrimary,
            ),
            content = content,
        )
    }
}

object AppTheme {
    val current: AppThemeValues
        @Composable get() = LocalAppTheme.current
}

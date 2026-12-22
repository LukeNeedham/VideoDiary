package com.lukeneedham.videodiary.ui.theme

// lint:ignore no-material-theme: only AppTheme wraps Material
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
        // lint:ignore no-material-theme: the one place Material is set up from AppTheme
        MaterialTheme(
            colors = darkColors(
                primary = colors.accent.background,
                primaryVariant = colors.accent.background,
                secondary = colors.accept.background,
                background = colors.background,
                surface = colors.card,
                error = colors.failed,
                onPrimary = colors.accent.text,
                onSecondary = colors.accept.text,
                onBackground = colors.text,
                onSurface = colors.text,
            ),
            content = content,
        )
    }
}

object AppTheme {
    val current: AppThemeValues
        @Composable get() = LocalAppTheme.current
}

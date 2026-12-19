package com.lukeneedham.videodiary.ui.theme

// Only AppTheme wraps Material: NoMaterialTheme
import androidx.compose.material.MaterialTheme
import androidx.compose.material.darkColors
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily

val LocalAppTheme = staticCompositionLocalOf<AppThemeValues> { error("No AppTheme provided") }

private val darkTheme = AppThemeValues(
    background = AppBackground,
    card = AppSurface,
    textPrimary = Color.White,
    onAccent = Color.Black,
    accent = AccentHighlight,
    onAccept = Color.Black,
    accept = AccentAccept,
    error = Color(0xFFCF6679),
    fontFamily = FontFamily.Default,
)

@Composable
fun AppTheme(
    content: @Composable () -> Unit
) {
    val values = darkTheme
    CompositionLocalProvider(LocalAppTheme provides values) {
        // Material components used by the app read this; the app's own code reads AppTheme.current.
        @Suppress("NoMaterialTheme")
        MaterialTheme(
            colors = darkColors(
                primary = values.accent,
                primaryVariant = values.accent,
                secondary = values.accept,
                background = values.background,
                surface = values.card,
                error = values.error,
                onPrimary = values.onAccent,
                onSecondary = values.onAccept,
                onBackground = values.textPrimary,
                onSurface = values.textPrimary,
            ),
            content = content,
        )
    }
}

object AppTheme {
    val current: AppThemeValues
        @Composable get() = LocalAppTheme.current
}

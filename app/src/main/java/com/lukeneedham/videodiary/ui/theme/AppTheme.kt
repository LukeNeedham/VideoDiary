package com.lukeneedham.videodiary.ui.theme

// NoMaterialTheme: the app theme is where the Material theme is set up and read
import androidx.compose.material.MaterialTheme
import androidx.compose.material.darkColors
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val VideoDiaryColors = darkColors(
    primary = AccentHighlight,
    primaryVariant = AccentHighlight,
    secondary = AccentAccept,
    background = AppBackground,
    surface = AppSurface,
    onPrimary = Color.Black,
    onSecondary = Color.Black,
    onBackground = Color.White,
    onSurface = Color.White,
)

@Composable
fun AppTheme(
    content: @Composable () -> Unit
) {
    // NoMaterialTheme: the app theme is where the Material theme is set up and read
    MaterialTheme(
        colors = VideoDiaryColors,
        content = content,
    )
}

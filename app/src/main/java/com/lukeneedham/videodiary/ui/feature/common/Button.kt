package com.lukeneedham.videodiary.ui.feature.common

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.lukeneedham.videodiary.ui.theme.AppTheme

@Composable
fun Button(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    backgroundColor: Color = Color.Black,
    foregroundColor: Color = Color.White,
    shape: Shape = RoundedCornerShape(10.dp),
    contentPadding: PaddingValues = PaddingValues(10.dp),
) {
    val backgroundAlpha = if (enabled) 1f else 0.5f
    Box(
        contentAlignment = Alignment.Center,
        modifier = modifier
            .heightIn(min = 50.dp)
            .widthIn(min = 50.dp)
            .background(
                color = backgroundColor.copy(alpha = backgroundAlpha),
                shape = shape,
            )
            .clickable(enabled = enabled) {
                onClick()
            }
            .padding(contentPadding)
    ) {
        Text(
            text = text,
            color = foregroundColor,
        )
    }
}

@Preview
@Composable
private fun PreviewButton() {
    AppTheme {
        Button(
            text = "Test",
            enabled = true,
            onClick = {}
        )
    }
}
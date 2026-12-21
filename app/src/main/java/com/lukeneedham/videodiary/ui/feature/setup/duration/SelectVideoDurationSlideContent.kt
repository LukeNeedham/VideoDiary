package com.lukeneedham.videodiary.ui.feature.setup.duration

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.lukeneedham.videodiary.R
import com.lukeneedham.videodiary.ui.feature.common.IntPicker
import com.lukeneedham.videodiary.ui.feature.setup.SetupStepHeader
import com.lukeneedham.videodiary.ui.theme.AppTheme

@Composable
internal fun SelectVideoDurationSlideContent(
    seconds: Int,
    setSeconds: (Int) -> Unit,
) {
    Column(
        modifier = Modifier.fillMaxSize()
    ) {
        SetupStepHeader(
            iconRes = R.drawable.movie,
            title = "Select the duration of each video",
            description = "How many seconds should each daily recording last?",
            modifier = Modifier.padding(top = 20.dp),
        )

        Box(
            contentAlignment = Alignment.Center,
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth(),
        ) {
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                IntPicker(
                    value = seconds, setValue = setSeconds,
                )
                Spacer(modifier = Modifier.height(12.dp))
                Text(text = "seconds", color = Color.Gray)
            }
        }
    }
}

@Preview
@Composable
private fun Preview() {
    AppTheme {
        SelectVideoDurationSlideContent(
            seconds = 1,
            setSeconds = {},
        )
    }
}

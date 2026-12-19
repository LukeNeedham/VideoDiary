package com.lukeneedham.videodiary.ui.feature.calendar.component.day.card

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import com.lukeneedham.videodiary.domain.model.Video
import com.lukeneedham.videodiary.ui.feature.calendar.MockDataCalendar
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.VideoPlayer
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.VideoPlayerController
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.rememberVideoPlayerController
import com.lukeneedham.videodiary.ui.theme.AppTheme
import java.io.File

@Composable
fun CalendarDayCardVideo(
    video: File,
    thumbnailFile: File?,
    videoAspectRatio: Float,
    videoPlayerController: VideoPlayerController,
) {
    Box(
        contentAlignment = Alignment.Center,
        modifier = Modifier
            .fillMaxSize()
    ) {
        VideoPlayer(
            video = Video.PersistedFile(video),
            thumbnailFile = thumbnailFile,
            aspectRatio = videoAspectRatio,
            controller = videoPlayerController,
            // The live player is hosted once, persistently, in CalendarScroller instead.
            showPlayer = false,
        )
    }
}

@Preview
@Composable
private fun PreviewCalendarDayCardVideo() {
    AppTheme {
        CalendarDayCardVideo(
            video = MockDataCalendar.file,
            thumbnailFile = null,
            videoAspectRatio = 1f,
            videoPlayerController = rememberVideoPlayerController(),
        )
    }
}
package com.lukeneedham.videodiary.ui.feature.calendar.component.day

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import com.lukeneedham.videodiary.domain.model.Day
import com.lukeneedham.videodiary.ui.feature.calendar.MockDataCalendar
import com.lukeneedham.videodiary.ui.feature.calendar.component.day.card.CalendarDayCard
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.VideoPlayerController
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.rememberVideoPlayerController
import com.lukeneedham.videodiary.ui.theme.AppTheme
import java.time.LocalDate

@Composable
fun CalendarDayContent(
    day: Day,
    today: LocalDate,
    videoAspectRatio: Float,
    videoPlayerController: VideoPlayerController,
    allowEditPastDays: Boolean,
    onRecordVideoClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    CalendarDayCard(
        day = day,
        today = today,
        videoAspectRatio = videoAspectRatio,
        allowRetakeForPastDays = allowEditPastDays,
        onRecordVideoClick = onRecordVideoClick,
        videoPlayerController = videoPlayerController,
        modifier = modifier.fillMaxSize(),
    )
}

@Preview
@Composable
private fun PreviewCalendarDayContent() {
    AppTheme {
        CalendarDayContent(
            day = MockDataCalendar.dayWithVideo,
            today = MockDataCalendar.today,
            allowEditPastDays = false,
            onRecordVideoClick = {},
            videoAspectRatio = 1f,
            videoPlayerController = rememberVideoPlayerController(),
        )
    }
}

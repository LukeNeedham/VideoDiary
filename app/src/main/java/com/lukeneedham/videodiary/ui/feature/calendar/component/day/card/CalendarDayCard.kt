package com.lukeneedham.videodiary.ui.feature.calendar.component.day.card

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import com.lukeneedham.videodiary.domain.model.Day
import com.lukeneedham.videodiary.ui.feature.calendar.MockDataCalendar
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.VideoPlayerController
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.rememberVideoPlayerController
import com.lukeneedham.videodiary.ui.theme.AppTheme
import java.time.LocalDate

@Composable
fun CalendarDayCard(
    day: Day,
    today: LocalDate,
    videoAspectRatio: Float,
    videoPlayerController: VideoPlayerController,
    allowRetakeForPastDays: Boolean,
    onRecordVideoClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        contentAlignment = Alignment.Center,
        modifier = modifier
    ) {
        val video = day.videoFile
        val isToday = day.date == today
        if (video == null) {
            if (isToday) {
                CalendarDayCardTodayMissing(
                    modifier = Modifier.clickable {
                        onRecordVideoClick()
                    }
                )
            } else {
                CalendarDayCardPastMissing(
                    onRecordVideoClick = if (allowRetakeForPastDays) {
                        { onRecordVideoClick() }
                    } else {
                        null
                    }
                )
            }
        } else {
            CalendarDayCardVideo(
                video = video,
                thumbnailFile = day.thumbnailFile,
                videoAspectRatio = videoAspectRatio,
                videoPlayerController = videoPlayerController,
            )
        }
    }
}

@Preview
@Composable
private fun PreviewCalendarDayCard() {
    AppTheme {
        CalendarDayCard(
            day = MockDataCalendar.dayWithVideo,
            today = MockDataCalendar.today,
            videoAspectRatio = 1f,
            allowRetakeForPastDays = false,
            onRecordVideoClick = {},
            videoPlayerController = rememberVideoPlayerController(),
        )
    }
}
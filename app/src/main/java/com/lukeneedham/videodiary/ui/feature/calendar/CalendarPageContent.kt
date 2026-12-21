package com.lukeneedham.videodiary.ui.feature.calendar

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.size
import androidx.compose.material.CircularProgressIndicator
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.lukeneedham.videodiary.domain.model.Day
import com.lukeneedham.videodiary.domain.model.ShareRequest
import com.lukeneedham.videodiary.ui.feature.calendar.component.CalendarDeleteConfirmDialog
import com.lukeneedham.videodiary.ui.feature.calendar.component.CalendarScroller
import com.lukeneedham.videodiary.ui.feature.common.datepicker.DiaryDatePickerSheet
import com.lukeneedham.videodiary.ui.feature.common.datepicker.groupedByMonth
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.VideoPlayerController
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.rememberVideoPlayerController
import com.lukeneedham.videodiary.ui.theme.AppBackground
import com.lukeneedham.videodiary.ui.theme.AppTheme
import java.time.LocalDate

@Composable
internal fun CalendarPageContent(
    days: List<Day>,
    months: List<List<Day>>,
    videoAspectRatio: Float?,
    today: LocalDate,
    currentDayIndex: Int,
    allowEditPastDays: Boolean,
    onRecordVideoClick: (date: LocalDate) -> Unit,
    onDeleteVideoClick: (date: LocalDate) -> Unit,
    goToDate: (date: LocalDate) -> Unit,
    goToToday: () -> Unit,
    setCurrentDayIndex: (Int) -> Unit,
    share: (ShareRequest) -> Unit,
    videoPlayerController: VideoPlayerController,
    onMenuClick: () -> Unit,
) {
    val currentDay = days[currentDayIndex]

    var showDayPickerDialog by remember { mutableStateOf(false) }
    var pendingDateToDelete: LocalDate? by remember { mutableStateOf(null) }

    // Pause the video while the date picker sheet is open, and resume it when it closes
    val isDayPickerOpen = showDayPickerDialog
    DisposableEffect(isDayPickerOpen) {
        if (isDayPickerOpen) {
            videoPlayerController.temporaryPause()
        }
        onDispose {
            if (isDayPickerOpen) {
                videoPlayerController.temporaryResume()
            }
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(AppBackground)
    ) {
        if (days.isNotEmpty()) {
            CalendarScroller(
                days = days,
                today = today,
                allowEditPastDays = allowEditPastDays,
                onRecordVideoClick = onRecordVideoClick,
                onDeleteVideoClick = {
                    pendingDateToDelete = it
                },
                openDayPicker = {
                    showDayPickerDialog = true
                },
                currentDayIndex = currentDayIndex,
                setCurrentDayIndex = setCurrentDayIndex,
                onMenuClick = onMenuClick,
                share = share,
                videoPlayerController = videoPlayerController,
            )
        } else {
            Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier.fillMaxSize()
            ) {
                CircularProgressIndicator(
                    color = AppTheme.current.colors.accent.background,
                    modifier = Modifier.size(50.dp)
                )
            }
        }

        if (showDayPickerDialog) {
            DiaryDatePickerSheet(
                months = months,
                videoAspectRatio = videoAspectRatio,
                today = today,
                initialFocusedDate = currentDay.date,
                onDateSelected = { date ->
                    goToDate(date)
                },
                onJumpToToday = goToToday,
                onDismiss = {
                    showDayPickerDialog = false
                }
            )
        }

        val dateToDelete = pendingDateToDelete
        if (dateToDelete != null) {
            CalendarDeleteConfirmDialog(
                dismiss = {
                    pendingDateToDelete = null
                },
                onConfirm = {
                    onDeleteVideoClick(dateToDelete)
                },
            )
        }
    }
}

@Composable
private fun PreviewOf(
    currentDayIndex: Int,
) {
    Box(
        modifier = Modifier.background(AppBackground)
    ) {
        CalendarPageContent(
            days = MockDataCalendar.days,
            months = MockDataCalendar.days.groupedByMonth(),
            videoAspectRatio = 9f / 16f,
            today = MockDataCalendar.today,
            currentDayIndex = currentDayIndex,
            allowEditPastDays = false,
            onRecordVideoClick = {},
            onDeleteVideoClick = {},
            goToDate = {},
            goToToday = {},
            setCurrentDayIndex = {},
            share = {},
            videoPlayerController = rememberVideoPlayerController(),
            onMenuClick = {},
        )
    }
}

@Preview
@Composable
private fun Preview() {
    AppTheme {
        PreviewOf(currentDayIndex = 0)
    }
}

@Preview
@Composable
private fun PreviewDay2() {
    AppTheme {
        PreviewOf(currentDayIndex = 1)
    }
}

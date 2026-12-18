package com.lukeneedham.videodiary.ui.feature.calendar

import androidx.compose.runtime.Composable
import com.lukeneedham.videodiary.domain.model.ShareRequest
import java.time.LocalDate

@Composable
fun CalendarPage(
    viewModel: CalendarViewModel,
    onRecordVideoClick: (date: LocalDate) -> Unit,
    onMenuClick: () -> Unit,
    share: (ShareRequest) -> Unit,
) {
    CalendarPageContent(
        days = viewModel.days,
        today = viewModel.today,
        currentDayIndex = viewModel.currentDayIndex,
        allowEditPastDays = viewModel.allowEditPastDays,
        onRecordVideoClick = onRecordVideoClick,
        onDeleteVideoClick = viewModel::deleteVideo,
        goToDate = viewModel::goToDate,
        goToToday = viewModel::goToToday,
        setCurrentDayIndex = viewModel::setCurrentDay,
        share = share,
        videoPlayerController = viewModel.videoPlayerController,
        onMenuClick = onMenuClick,
    )
}

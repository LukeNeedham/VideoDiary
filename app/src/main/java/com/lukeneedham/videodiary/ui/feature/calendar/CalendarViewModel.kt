package com.lukeneedham.videodiary.ui.feature.calendar

import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.lukeneedham.videodiary.data.persistence.SettingsDao
import com.lukeneedham.videodiary.data.persistence.VideosDao
import com.lukeneedham.videodiary.data.repository.CalendarRepository
import com.lukeneedham.videodiary.data.repository.VideoResolutionRepository
import com.lukeneedham.videodiary.data.repository.CurrentDateRepository
import com.lukeneedham.videodiary.domain.model.Day
import com.lukeneedham.videodiary.ui.feature.common.datepicker.groupedByMonth
import com.lukeneedham.videodiary.ui.feature.common.videoplayer.VideoPlayerController
import kotlinx.coroutines.launch
import java.time.LocalDate

class CalendarViewModel(
    private val calendarRepository: CalendarRepository,
    private val currentDateRepository: CurrentDateRepository,
    private val videosDao: VideosDao,
    private val settingsDao: SettingsDao,
    private val videoResolutionRepository: VideoResolutionRepository,
) : ViewModel() {

    /**
     * Video Player Controller, shared across the whole calendar.
     * This allows playback settings (like muted state) to persist across days.
     */
    val videoPlayerController = VideoPlayerController()

    var days by mutableStateOf<List<Day>>(emptyList())
        private set

    /** The days grouped by calendar month, for the date picker */
    val months by derivedStateOf { days.groupedByMonth() }

    var videoAspectRatio by mutableStateOf<Float?>(null)
        private set

    /** Today, which changes at midnight. The UI never reads the clock: it is given this */
    var today by mutableStateOf(currentDateRepository.today())
        private set

    val startDate by derivedStateOf {
        days.firstOrNull()?.date ?: today
    }

    var currentDayIndex by mutableIntStateOf(0)
        private set

    var allowEditPastDays by mutableStateOf(false)
        private set

    init {
        viewModelScope.launch {
            videoAspectRatio = videoResolutionRepository.getAspectRatio()
        }
        viewModelScope.launch {
            currentDateRepository.currentDate.collect { today = it }
        }
        viewModelScope.launch {
            settingsDao.getAllowEditPastDaysFlow().collect { allow ->
                allowEditPastDays = allow
            }
        }
        viewModelScope.launch {
            calendarRepository.allDays.collect { newDays ->
                val oldDays = days
                val oldIndex = currentDayIndex
                days = newDays
                currentDayIndex = CalendarDayIndex.resolveCurrent(oldDays, oldIndex, newDays)
            }
        }
    }

    fun deleteVideo(date: LocalDate) {
        videosDao.deleteVideo(date)
    }

    fun setCurrentDay(index: Int) {
        currentDayIndex = index
    }

    fun goToToday() {
        goToDate(today)
    }

    fun goToDate(date: LocalDate) {
        val index = days.indexOfFirst { day ->
            day.date == date
        }
        if (index != -1) {
            currentDayIndex = index
        }
    }
}

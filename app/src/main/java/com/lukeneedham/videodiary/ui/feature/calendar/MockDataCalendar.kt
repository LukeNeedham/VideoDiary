package com.lukeneedham.videodiary.ui.feature.calendar

import com.lukeneedham.videodiary.domain.model.Day
import java.io.File
import java.time.LocalDate

object MockDataCalendar {
    val startDate = LocalDate.of(2024, 3, 27)

    /** A fixed "today": the previews must not change with the date they are rendered on */
    val today = LocalDate.of(2025, 1, 15)

    val file = File("")
    val dayWithVideo = Day(
        date = LocalDate.of(2024, 12, 27),
        videoFile = file,
        today = today,
    )
    val dayWithoutVideo = Day(
        date = today,
        videoFile = null,
        today = today,
    )
    val days = listOf(
        dayWithVideo,
        dayWithoutVideo,
    )

}
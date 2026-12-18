package com.lukeneedham.videodiary.domain.model

import java.io.File
import java.time.LocalDate

data class Day(
    val date: LocalDate,
    val videoFile: File?,
    val thumbnailFile: File? = null,
    /** What counts as today. Only a preview or a test sets it, to a fixed date, so that it does not change with the clock */
    val today: LocalDate = LocalDate.now(),
) {
    val isToday = today == date
    val video = videoFile?.let { Video.PersistedFile(it) }
}
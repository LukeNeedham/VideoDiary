package com.lukeneedham.videodiary.domain.model

import java.io.File
import java.time.LocalDate

data class Day(
    val date: LocalDate,
    val videoFile: File?,
    val thumbnailFile: File? = null,
) {
    val video = videoFile?.let { Video.PersistedFile(it) }
}
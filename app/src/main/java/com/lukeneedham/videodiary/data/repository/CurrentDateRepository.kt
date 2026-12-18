package com.lukeneedham.videodiary.data.repository

import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.flow
import java.time.Duration
import java.time.LocalDate
import java.time.LocalDateTime

/** The one place that reads the clock for the date: the view models take today from here, the UI never reads it */
class CurrentDateRepository {
    fun today(): LocalDate = LocalDate.now()

    /** Today, and again every time it changes at midnight */
    val currentDate: Flow<LocalDate> = flow {
        while (true) {
            val now = today()
            emit(now)
            val tomorrow = now.plusDays(1).atStartOfDay()
            val delayMillis = Duration.between(
                LocalDateTime.now(),
                tomorrow
            ).toMillis().coerceAtLeast(1000)
            delay(delayMillis)
        }
    }.distinctUntilChanged()
}

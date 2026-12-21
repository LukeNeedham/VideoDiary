package com.lukeneedham.videodiary.ui.feature.setup

import android.util.Size
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import com.lukeneedham.videodiary.data.android.PermissionChecker
import com.lukeneedham.videodiary.data.persistence.SettingsDao
import com.lukeneedham.videodiary.data.persistence.VideosDao
import com.lukeneedham.videodiary.data.repository.VideoResolutionRepository
import com.lukeneedham.videodiary.domain.model.CameraResolutionRotation
import com.lukeneedham.videodiary.domain.model.Orientation
import com.lukeneedham.videodiary.domain.model.VideoStorageLocation
import com.lukeneedham.videodiary.ui.permissions.RequiredPermissions
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext
import kotlin.time.Duration.Companion.seconds

/**
 * The state of the whole onboarding flow: the granted permissions, and the choice made on each step (orientation, video
 * storage, resolution, video duration) with what saving it does. The steps are plain slides of the one pager and own
 * nothing: the "Next" button of a step calls the matching `save…` here, and the page moves on when it returns. A save is
 * never cancelled part way (the page leaving the screen, a rotation): it finishes, so the videos are never half moved.
 */
class SetupViewModel(
    private val permissionChecker: PermissionChecker,
    private val settingsDao: SettingsDao,
    private val videosDao: VideosDao,
    private val videoResolutionRepository: VideoResolutionRepository,
    private val ioDispatcher: CoroutineDispatcher,
) : ViewModel() {
    /**
     * Whether there is an SD card to choose. Read once, when onboarding starts: the storage step is only part of
     * onboarding if this is true, and the steps must not change part way through.
     */
    val isRemovableStorageAvailable: Boolean = videosDao.isRemovableStorageAvailable()

    val requiredPermissions = RequiredPermissions.permissions

    var acquiredPermissions: List<String> by mutableStateOf(loadAcquiredPermissions())
        private set

    fun onPermissionResult() {
        acquiredPermissions = loadAcquiredPermissions()
    }

    private fun loadAcquiredPermissions() = requiredPermissions
        .map { it.permission }
        .filter { permissionChecker.hasPermission(it) }

    // Orientation

    val orientationOptions = Orientation.entries

    var orientation: Orientation by mutableStateOf(Orientation.Portrait)
        private set

    fun onOrientationChange(newOrientation: Orientation) {
        orientation = newOrientation
    }

    suspend fun saveOrientation() {
        withContext(ioDispatcher + NonCancellable) {
            settingsDao.setOrientation(orientation)
        }
    }

    // Video storage

    val storageOptions = listOf(VideoStorageLocation.Internal, VideoStorageLocation.RemovableStorage)

    var storageLocation: VideoStorageLocation by mutableStateOf(VideoStorageLocation.Internal)
        private set

    var storageError: String? by mutableStateOf(null)
        private set

    fun onStorageLocationChange(newLocation: VideoStorageLocation) {
        storageLocation = newLocation
        storageError = null
    }

    /** Returns whether the videos are now in the chosen place: if not, [storageError] says why. */
    suspend fun saveStorage(): Boolean {
        val result = withContext(ioDispatcher + NonCancellable) { videosDao.moveVideosTo(storageLocation) }
        if (result.isFailure) {
            storageError = "Could not use the SD card. Check that it is inserted, or choose internal storage."
        }
        return result.isSuccess
    }

    // Resolution

    suspend fun saveResolution(resolution: Size, rotation: CameraResolutionRotation) {
        withContext(ioDispatcher + NonCancellable) {
            coroutineScope {
                listOf(
                    async { settingsDao.setResolution(resolution) },
                    async { settingsDao.setResolutionRotation(rotation) },
                ).awaitAll()
            }
            videoResolutionRepository.clearCache()
        }
    }

    // Video duration

    var durationSeconds by mutableIntStateOf(3)
        private set

    fun setDuration(seconds: Int) {
        if (seconds < 1) {
            return
        }
        durationSeconds = seconds
    }

    suspend fun saveDuration() {
        withContext(ioDispatcher + NonCancellable) {
            settingsDao.setVideoDuration(durationSeconds.seconds)
        }
    }
}

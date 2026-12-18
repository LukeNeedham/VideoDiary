package com.lukeneedham.videodiary.di

import android.net.Uri
import com.lukeneedham.videodiary.data.android.PermissionChecker
import com.lukeneedham.videodiary.data.android.RemovableStorageMonitor
import com.lukeneedham.videodiary.data.mapper.ThumbnailFileNameMapper
import com.lukeneedham.videodiary.data.mapper.VideoFileNameMapper
import com.lukeneedham.videodiary.data.persistence.SavedRecapsDao
import com.lukeneedham.videodiary.data.persistence.SettingsDao
import com.lukeneedham.videodiary.data.persistence.VideoExportDao
import com.lukeneedham.videodiary.data.persistence.VideoThumbnailExtractor
import com.lukeneedham.videodiary.data.persistence.VideosDao
import com.lukeneedham.videodiary.data.persistence.export.VideoExporter
import com.lukeneedham.videodiary.data.persistence.room.AppDatabase
import com.lukeneedham.videodiary.data.repository.CalendarRepository
import com.lukeneedham.videodiary.data.repository.CurrentDateRepository
import com.lukeneedham.videodiary.data.repository.MockDataRepository
import com.lukeneedham.videodiary.data.repository.VideoResolutionRepository
import com.lukeneedham.videodiary.ui.feature.calendar.CalendarViewModel
import com.lukeneedham.videodiary.ui.feature.common.datepicker.DiaryDatePickerViewModel
import com.lukeneedham.videodiary.ui.feature.debug.AppDebugViewModel
import com.lukeneedham.videodiary.ui.feature.permissions.RequestPermissionsViewModel
import com.lukeneedham.videodiary.ui.feature.recap.create.RecapCreateCustomViewModel
import com.lukeneedham.videodiary.ui.feature.storage.VideoStorageViewModel
import com.lukeneedham.videodiary.ui.feature.recap.create.RecapCreatePeriodListViewModel
import com.lukeneedham.videodiary.ui.feature.recap.hub.RecapHubViewModel
import com.lukeneedham.videodiary.ui.feature.recap.model.RecapPeriodType
import com.lukeneedham.videodiary.ui.feature.recap.share.RecapShareViewModel
import com.lukeneedham.videodiary.ui.feature.recap.view.RecapViewViewModel
import com.lukeneedham.videodiary.ui.feature.record.check.CheckVideoViewModel
import com.lukeneedham.videodiary.ui.feature.record.film.RecordVideoViewModel
import com.lukeneedham.videodiary.ui.feature.setup.duration.SelectVideoDurationViewModel
import com.lukeneedham.videodiary.ui.feature.setup.orientation.SetupSelectOrientationViewModel
import com.lukeneedham.videodiary.ui.feature.setup.resolution.SetupSelectResolutionViewModel
import com.lukeneedham.videodiary.ui.feature.setup.storage.SetupSelectStorageViewModel
import com.lukeneedham.videodiary.ui.media.VideoPlayerHolder
import com.lukeneedham.videodiary.ui.root.RootViewModel
import com.lukeneedham.videodiary.ui.share.Sharer
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import org.koin.android.ext.koin.androidContext
import org.koin.core.module.dsl.viewModel
import org.koin.dsl.module
import java.time.LocalDate

object KoinModules {
    val modules = listOf(
        getUtil(),
        getData(),
        getRepositories(),
        getNonAndroidViewModel(),
        getViewModel(),
        getPersistence(),
        getUi(),
    )

    private fun getUtil() = module {
        factory<CoroutineDispatcher>(KoinQualifier.Dispatcher.io) { Dispatchers.IO }
        factory<CoroutineDispatcher>(KoinQualifier.Dispatcher.default) { Dispatchers.Default }
        factory<CoroutineDispatcher>(KoinQualifier.Dispatcher.main) { Dispatchers.Main }
        factory {
            Sharer(
                context = androidContext(),
            )
        }
    }

    private fun getData() = module {
        factory { VideoFileNameMapper() }
        factory { ThumbnailFileNameMapper() }
        factory { VideoThumbnailExtractor() }
        factory {
            PermissionChecker(
                context = androidContext(),
            )
        }
        single {
            RemovableStorageMonitor(
                context = androidContext(),
                videosDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        single {
            VideosDao(
                context = androidContext(),
                settingsDao = get(),
                videoFileNameMapper = get(),
                thumbnailFileNameMapper = get(),
                videoThumbnailExtractor = get(),
            )
        }
        factory {
            VideoExporter(
                context = androidContext(),
            )
        }
        factory {
            VideoExportDao(
                context = androidContext(),
                videoExporter = get(),
            )
        }
        single {
            SavedRecapsDao(
                roomDao = get<AppDatabase>().savedRecapDao(),
            )
        }
    }

    private fun getRepositories() = module {
        single {
            CurrentDateRepository()
        }
        single {
            CalendarRepository(
                videosDao = get(),
                videoFileNameMapper = get(),
                currentDateRepository = get(),
            )
        }
        single {
            VideoResolutionRepository(
                settingsDao = get(),
            )
        }
        factory {
            MockDataRepository(
                videosDao = get(),
            )
        }
    }

    private fun getViewModel() = module {
        viewModel {
            RootViewModel(
                settingsDao = get(),
                permissionChecker = get(),
                videosDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        viewModel {
            RequestPermissionsViewModel(
                permissionChecker = get(),
            )
        }
        viewModel {
            SetupSelectResolutionViewModel(
                settingsDao = get(),
                videoResolutionRepository = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        viewModel {
            SetupSelectOrientationViewModel(
                settingsDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        viewModel {
            SetupSelectStorageViewModel(
                videosDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        viewModel {
            SelectVideoDurationViewModel(
                settingsDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        viewModel { (date: LocalDate) ->
            RecordVideoViewModel(
                date = date,
                settingsDao = get(),
                videosDao = get(),
            )
        }
        viewModel { (date: LocalDate, videoContentUri: Uri) ->
            CheckVideoViewModel(
                date = date,
                videoContentUri = videoContentUri,
                videosDao = get(),
            )
        }
        viewModel {
            CalendarViewModel(
                calendarRepository = get(),
                currentDateRepository = get(),
                videosDao = get(),
                settingsDao = get(),
            )
        }
        viewModel {
            VideoStorageViewModel(
                settingsDao = get(),
                videosDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
        viewModel {
            RecapCreateCustomViewModel(
                calendarRepository = get(),
                savedRecapsDao = get(),
            )
        }
        viewModel { (periodType: RecapPeriodType) ->
            RecapCreatePeriodListViewModel(
                periodType = periodType,
                calendarRepository = get(),
            )
        }
        viewModel { (startDate: LocalDate, endDate: LocalDate, name: String, savedRecapId: String?) ->
            RecapViewViewModel(
                startDate = startDate,
                endDate = endDate,
                initialName = name,
                initialSavedRecapId = savedRecapId,
                calendarRepository = get(),
                savedRecapsDao = get(),
            )
        }
        viewModel { (startDate: LocalDate, endDate: LocalDate, name: String) ->
            RecapShareViewModel(
                startDate = startDate,
                endDate = endDate,
                initialName = name,
                videoExportDao = get(),
            )
        }
        viewModel {
            RecapHubViewModel(
                savedRecapsDao = get(),
                videosDao = get(),
                videoResolutionRepository = get(),
            )
        }
        viewModel {
            AppDebugViewModel(
                mockDataRepository = get(),
                settingsDao = get(),
                videosDao = get(),
                ioDispatcher = get(KoinQualifier.Dispatcher.io),
            )
        }
    }

    private fun getNonAndroidViewModel() = module {
        factory {
            DiaryDatePickerViewModel(
                calendarRepository = get(),
                currentDateRepository = get(),
                videoResolutionRepository = get(),
                mainDispatcher = get(KoinQualifier.Dispatcher.main)
            )
        }
    }

    private fun getPersistence() = module {
        /*
        Daos based on Prefs data store need to be singletons,
        since only 1 DataStore can be active at a time for each underlying file.
        Otherwise we get IllegalStateExceptions.
         */
        single {
            SettingsDao(
                context = androidContext(),
            )
        }
        single {
            AppDatabase.create(androidContext())
        }
    }

    private fun getUi() = module {
        single {
            VideoPlayerHolder(
                context = androidContext(),
            )
        }
    }

}

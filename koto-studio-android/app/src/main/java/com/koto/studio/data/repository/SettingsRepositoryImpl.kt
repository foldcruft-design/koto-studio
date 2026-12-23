package com.koto.studio.data.repository

import com.koto.studio.data.local.SettingsDataStore
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.repository.SettingsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first

class SettingsRepositoryImpl(
    private val dataStore: SettingsDataStore
) : SettingsRepository {
    override val settings: Flow<StudioSettings> = dataStore.settingsFlow

    override suspend fun update(transform: (StudioSettings) -> StudioSettings) {
        val next = transform(dataStore.settingsFlow.first())
        dataStore.save(next)
    }
}

package com.koto.studio.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(
    entities = [ProjectEntity::class, FileHistoryEntity::class, UnsavedDraftEntity::class],
    version = 1,
    exportSchema = false
)
abstract class KotoDatabase : RoomDatabase() {
    abstract fun projectDao(): ProjectDao
    abstract fun fileHistoryDao(): FileHistoryDao
    abstract fun unsavedDraftDao(): UnsavedDraftDao

    companion object {
        fun create(context: Context): KotoDatabase =
            Room.databaseBuilder(
                context.applicationContext,
                KotoDatabase::class.java,
                "koto_studio.db"
            ).fallbackToDestructiveMigration().build()
    }
}

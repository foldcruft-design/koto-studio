package com.koto.studio.navigation

object KotoRoutes {
    const val HOME = "home"
    const val SETTINGS = "settings"
    const val EDITOR = "editor/{projectId}"
    const val PREVIEW = "preview/{projectId}"

    fun editor(projectId: String) = "editor/$projectId"
    fun preview(projectId: String) = "preview/$projectId"
}

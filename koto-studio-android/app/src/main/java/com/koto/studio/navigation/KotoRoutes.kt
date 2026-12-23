package com.koto.studio.navigation

object KotoRoutes {
    const val HOME = "home"
    const val SETTINGS = "settings"
    const val EDITOR = "editor/{projectId}"
    const val PREVIEW = "preview/{projectId}"
    const val PACKAGES = "packages/{projectId}"

    fun editor(projectId: String) = "editor/$projectId"
    fun preview(projectId: String) = "preview/$projectId"
    fun packages(projectId: String) = "packages/$projectId"
}

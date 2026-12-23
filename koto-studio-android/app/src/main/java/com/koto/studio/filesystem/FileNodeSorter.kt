package com.koto.studio.filesystem

import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FileSortMode

object FileNodeSorter {
    fun sort(nodes: List<FileNode>, mode: FileSortMode): List<FileNode> {
        val comparator = when (mode) {
            FileSortMode.NAME_ASC -> compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() }
            FileSortMode.NAME_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.name.lowercase() }
            FileSortMode.MODIFIED_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.lastModifiedMillis }
            FileSortMode.SIZE_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.sizeBytes }
        }
        return nodes.sortedWith(comparator).map { node ->
            if (node.isDirectory) node.copy(children = sort(node.children, mode)) else node
        }
    }
}

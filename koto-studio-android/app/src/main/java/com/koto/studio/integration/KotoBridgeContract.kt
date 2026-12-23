package com.koto.studio.integration

/**
 * IPC contract reserving secure future interoperability between Koto Companion and Koto Studio.
 * Companion hosts personal assistant, mascot, voice & models.
 * Studio hosts code editor, projects, static analysis & software engineering.
 */
object KotoBridgeContract {
    const val ACTION_MODEL_REQUEST = "com.koto.bridge.ACTION_MODEL_REQUEST"
    const val PERMISSION_BRIDGE = "com.koto.bridge.permission.INVOKE_MODEL"
    const val PROTOCOL_VERSION = 1

    const val EXTRA_REQUEST_ID = "extra_request_id"
    const val EXTRA_PAYLOAD_JSON = "extra_payload_json"
    const val EXTRA_SOURCE_PACKAGE = "extra_source_package"
}

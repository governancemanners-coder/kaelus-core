package com.zmcenter.hub.utils

import kotlinx.serialization.Serializable

@Serializable
data class RemoteDomainConfig(
    val version: String,
    val service_domains: Map<String, List<String>>,
    val always_blocked_domains: Map<String, List<String>>,
    val common_auth_domains: List<String>,
    val tracking_params: List<String>
)


@Serializable
data class AiServiceConfig(
    val version: String, val ai_services: List<List<String>>
)
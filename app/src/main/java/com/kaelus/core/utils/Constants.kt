package com.kaelus.core.utils

import com.kaelus.core.models.AiService

const val USER_AGENT_DESKTOP =
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
const val USER_AGENT_MOBILE =
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.7632.121 Mobile Safari/537.36"
const val GITHUB_USER_NAME = "kaeluscore"
const val GITHUB_REPO_NAME = "kaeluscore-hub"
const val SUPPORT_EMAIL = "support@kaeluscore.io"
const val CLOUD_BASE_URL = "https://kaeluscore.github.io/hub-config-data/"
const val AI_SERVICES_FILE = "ai_services_list.json"
const val DOMAIN_AND_RULES_FILE = "domain_filtering_rules.json"

var aiServices: List<AiService> = emptyList()
import json
import os

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "connections": [
        {
            "name": "NVIDIA",
            "base_url": "https://integrate.api.nvidia.com/v1",
            "api_key": "",
            "models": [
                "nvidia/llama-3.1-nemotron-70b-instruct",
                "nvidia/llama-3.1-nemotron-ultra-253b-v1",
                "nvidia/nemotron-4-340b-instruct",
            ],
            "selected_model": "nvidia/llama-3.1-nemotron-70b-instruct",
        },
        {
            "name": "Gemini",
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "api_key": "",
            "models": [
                "gemini-2.0-flash",
                "gemini-2.0-pro",
                "gemini-2.5-flash-preview-04-17",
            ],
            "selected_model": "gemini-2.0-flash",
        },
        {
            "name": "GLM",
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "api_key": "",
            "models": [
                "glm-4-plus",
                "glm-4-flash",
                "glm-4-air",
                "glm-4-long",
            ],
            "selected_model": "glm-4-plus",
        },
    ],
    "active_connection": None,
}

def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        config = _deep_merge(dict(DEFAULT_CONFIG), saved)
        return config
    return dict(DEFAULT_CONFIG)

def _deep_merge(base: dict, override: dict) -> dict:
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], list) and isinstance(value, list):
            result[key] = value
        elif key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result

def save_config(config: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def reset_defaults():
    save_config(dict(DEFAULT_CONFIG))
    return dict(DEFAULT_CONFIG)

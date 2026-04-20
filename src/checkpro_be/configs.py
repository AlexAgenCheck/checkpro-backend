import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class SettingsBase(BaseSettings):
    ENV: str
    SECRET_KEY: str

    DATABASE_URL: str

    SENTRY_DNS: str

    TIME_ZONE: str = "UTC"


class SettingsLocal(SettingsBase):
    model_config = SettingsConfigDict(env_file=".envs/.local/.env")


class SettingsTesting(SettingsBase):
    model_config = SettingsConfigDict(env_file=".envs/.testing/.env")


class SettingsProduction(SettingsBase):
    pass


@lru_cache
def get_settings():
    env = os.getenv("ENV", "local")
    if env == "local":
        return SettingsLocal()
    elif env == "testing":
        return SettingsTesting()
    elif env in ["production", "staging"]:
        return SettingsProduction()
    else:
        raise ValueError(f"Invalid environment: {env}")

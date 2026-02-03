from functools import lru_cache
from .app import AppSettings
from .secrets import load_secrets, SecretSettings


class Settings:
    def __init__(self):
        self.app = AppSettings()
        self.secrets: SecretSettings = load_secrets(self.app.env)

@lru_cache
def get_settings() -> Settings:
    return Settings()

app_settings = get_settings().app
secrets = get_settings().secrets

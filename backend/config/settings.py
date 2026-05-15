"""Central settings. Uses a .env file in the backend folder when present."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven configuration. Extend this as you add features."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "K8s Dependency Platform API"
    debug: bool = False

    prometheus_base_url: str = "http://localhost:9090"

    # If unset, kubectl default (~/.kube/config + current context), e.g. minikube.
    kubeconfig_path: str | None = None  # env: KUBECONFIG_PATH


@lru_cache
def get_settings() -> Settings:
    """Return cached settings so FastAPI can inject them efficiently."""
    return Settings()

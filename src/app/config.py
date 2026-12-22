from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    target_url: str = "https://httpbin.org/get"
    timeout_s: float = 5.0
    retries: int = 2

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            target_url=os.getenv("APP_TARGET_URL", "https://httpbin.org/get"),
            timeout_s=float(os.getenv("APP_TIMEOUT_S", "5.0")),
            retries=max(0, int(os.getenv("APP_RETRIES", "2"))),
        )

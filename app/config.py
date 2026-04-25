import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self):
        self.env = os.getenv("ENV", "sandbox").lower()

        self.paddle_sandbox_secret = os.getenv("PADDLE_SANDBOX_SECRET")
        self.paddle_prod_secret = os.getenv("PADDLE_PROD_SECRET")

        # 🔐 Nuevo: secreto de licencias (CRÍTICO)
        self.license_secret = os.getenv("LICENSE_SECRET")

        self._validate()

    def _validate(self):
        # 🔐 Validación de secretos Paddle
        if self.env == "production":
            if not self.paddle_prod_secret:
                raise ValueError("Missing PADDLE_PROD_SECRET")
        else:
            if not self.paddle_sandbox_secret:
                raise ValueError("Missing PADDLE_SANDBOX_SECRET")

        # 🔐 Validación secreto licencias
        if not self.license_secret:
            raise ValueError("Missing LICENSE_SECRET")

    @property
    def paddle_secret(self) -> str:
        if self.env == "production":
            return self.paddle_prod_secret
        return self.paddle_sandbox_secret


settings = Settings()
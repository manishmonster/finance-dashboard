from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    secret_key: str
    access_token_minutes: int = 60
    # Set ALLOW_REGISTRATION=false on a public demo so strangers can't create accounts.
    allow_registration: bool = True


settings = Settings()

from src.config.settings import Config

def get_base_url() -> str:
    if Config.ENV == "development":
        return f"{Config.DEV_BASE_URL}:{Config.PORT}"  # Include port in dev
    elif Config.ENV == "test":
        return Config.TEST_BASE_URL
    elif Config.ENV == "production":
        return Config.PROD_BASE_URL
    else:
        return f"http://localhost:{Config.PORT}"  # fallback

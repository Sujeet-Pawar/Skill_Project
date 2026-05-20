from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "recommendation_db"
    MODEL_PATH: str = "app/ml/models/"
    ITEMS_CSV: str = "data/item_properties_part1.csv"
    INTERACTIONS_CSV: str = "data/events.csv"

    class Config:
        env_file = ".env"


settings = Settings()

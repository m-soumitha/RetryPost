from app.core.database import create_tables
from app.models import Base, WebhookEndpoint, Event


def main():
    print("Initializing RetryPost database...")

    create_tables()

    print("Database tables created successfully.")


if __name__ == "__main__":
    main()
# from sqlalchemy.ext.asyncio import (
#     create_async_engine,
#     AsyncSession,
#     async_sessionmaker
# )
# from sqlalchemy.engine import URL

# from app.core.config import settings


# DATABASE_URL = URL.create(
#     drivername="postgresql+asyncpg",
#     username=settings.DB_USER,
#     password=settings.DB_PASSWORD,
#     host=settings.DB_HOST,
#     port=settings.DB_PORT,
#     database=settings.DB_NAME
# )

# async_engine = create_async_engine(
#     DATABASE_URL,
#     pool_pre_ping=True
# )

# AsyncSessionLocal = async_sessionmaker(
#     bind=async_engine,
#     class_=AsyncSession,
#     expire_on_commit=False,
#     autoflush=False
# )


# async def get_async_db():
#     async with AsyncSessionLocal() as db:
#         yield db
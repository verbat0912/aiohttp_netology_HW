import os
import datetime
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, mapped_column, MappedColumn
from sqlalchemy import Integer, String, DateTime, func

POSTGRES_PASSWORD=os.getenv("POSTGRES_PASSWORD", "secret")
POSTGRES_USER=os.getenv("POSTGRES_USER", "postgres")
POSTGRES_DB=os.getenv("POSTGRES_DB", "aiohttp")
POSTGRES_HOST=os.getenv("POSTGRES_HOST", "db")
POSTGRES_PORT=os.getenv("POSTGRES_PORT", "5431")

POSTGRES_DSN = (
    f"postgresql+asyncpg://"
    f"{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/"
    f"{POSTGRES_DB}"
)

engine = create_async_engine(POSTGRES_DSN)
AsyncSession = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase, AsyncAttrs):

    @property
    def id_dict(self):
        return{"id": self.id}

class Ads(Base):

    __tablename__= "AdsTable"

    id:MappedColumn[int] = mapped_column(Integer, primary_key=True)
    title:MappedColumn[str] = mapped_column(String, unique=True)
    description: MappedColumn[str] = mapped_column(String, unique=True)
    creation_date: MappedColumn[datetime.datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )
    creator_name:MappedColumn[str] = mapped_column(String, unique=True)

    @property
    def dict(self):
        return {
            "id":self.id,
            "title":self.title,
            "description":self.description,
            "creation_date": int(self.creation_date.timestamp()),
            "creator_name":self.creator_name,
        }

async def init_orm():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def close_orm():
    await engine.dispose()
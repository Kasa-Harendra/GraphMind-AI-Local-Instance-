import asyncio
import sys
import os
from typing import List, Tuple

# Add the parent directory to sys.path to import app settings
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
import asyncpg
from neo4j import AsyncGraphDatabase
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as redis
from qdrant_client import AsyncQdrantClient
import httpx

async def check_postgres():
    try:
        conn = await asyncpg.connect(
            user=settings.POSTGRES_USER,
            password=settings.POSTGRES_PASSWORD,
            host=settings.POSTGRES_SERVER,
            port=settings.POSTGRES_PORT,
            database=settings.POSTGRES_DB
        )
        await conn.close()
        return True, "Success"
    except Exception as e:
        return False, str(e)

async def check_neo4j():
    try:
        driver = AsyncGraphDatabase.driver(
            settings.NEO4J_URI, 
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
        async with driver.session() as session:
            await session.run("RETURN 1")
        await driver.close()
        return True, "Success"
    except Exception as e:
        return False, str(e)

async def check_mongodb():
    try:
        client = AsyncIOMotorClient(settings.MONGODB_URI)
        await client.admin.command('ping')
        return True, "Success"
    except Exception as e:
        return False, str(e)

async def check_redis():
    try:
        r = redis.from_url(settings.REDIS_URL)
        await r.ping()
        await r.close()
        return True, "Success"
    except Exception as e:
        return False, str(e)

async def check_qdrant():
    try:
        client = AsyncQdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
        await client.get_collections()
        await client.close()
        return True, "Success"
    except Exception as e:
        return False, str(e)

async def check_ollama():
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5.0)
            if response.status_code == 200:
                return True, "Success"
            return False, f"Status code: {response.status_code}"
    except Exception as e:
        return False, str(e)

async def main():
    print("Starting GraphMind AI Connection Verification...")
    print("-" * 50)
    
    tasks = [
        ("PostgreSQL", check_postgres()),
        ("Neo4j", check_neo4j()),
        ("MongoDB", check_mongodb()),
        ("Redis", check_redis()),
        ("Qdrant", check_qdrant()),
        ("Ollama", check_ollama()),
    ]
    
    for name, task in tasks:
        success, message = await task
        status = "[OK]" if success else "[FAILED]"
        print(f"{name:<15} {status} {message if not success else ''}")
    
    print("-" * 50)
    print("Verification Complete.")

if __name__ == "__main__":
    asyncio.run(main())

import asyncio
import sys
import os

from app.core.config import settings
from app.services.llm import get_embeddings
from motor.motor_asyncio import AsyncIOMotorClient

async def main():
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.MONGODB_DB_NAME]
    
    query = "What is Chat with repo"
    graph_id = "6a70c163-8797-4ca2-ba0d-32aa0a6c7575"
    
    print(f"Generating embeddings for query: '{query}'...")
    embeddings_model = get_embeddings()
    query_vector = await embeddings_model.aembed_query(query)
    print(f"Generated vector of length {len(query_vector)}.")
    
    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index", 
                "path": "embedding",
                "queryVector": query_vector,
                "numCandidates": 50,
                "limit": 3,
                "filter": {"graph_id": graph_id}
            }
        },
        {"$project": {"_id": 0, "page_content": 1, "score": {"$meta": "vectorSearchScore"}}}
    ]
    
    print("Running $vectorSearch aggregation...")
    try:
        docs = await db["graph_embeddings"].aggregate(pipeline).to_list(length=3)
        print(f"Found {len(docs)} documents.")
        for d in docs:
            print(f"Score: {d.get('score')} | Content: {d.get('page_content')[:100]}...")
    except Exception as e:
        print(f"Error during vector search: {e}")

if __name__ == "__main__":
    asyncio.run(main())

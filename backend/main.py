# app/main.py
from fastapi import FastAPI, Depends
import os
from pathlib import Path
from fastapi import HTTPException

from .clients.embeddings_async import EmbeddingsAsyncClient
from .data_processor.company_data_processor import CompanyDataProcessor
from fastapi import WebSocket, WebSocketDisconnect

from typing import List

from model.company_model import CompanyModel
import json

embeddings_async_client_instance =  EmbeddingsAsyncClient()
def get_embedding_async_client() -> EmbeddingsAsyncClient:
    return embeddings_async_client_instance 

EMBEDDINGS_BATCH_SIZE = int(os.getenv("EMBEDDINGS_BATCH_SIZE", 100))

app = FastAPI(title="Backend")

@app.websocket("/generate-embeddings")
async def generate_embeddings(websocket: WebSocket, async_client = Depends(get_embedding_async_client)):
    await websocket.accept()

    await websocket.send_text("Waiting for 'start' command...")
    while True:
        data = await websocket.receive_text()
        if data.strip().lower() == "start":
            await websocket.send_text("Received 'start', processing embeddings...")
            break
    try:
        companyDataProcessor = CompanyDataProcessor()
        companies = await companyDataProcessor.read()                
        create_companies_list = lambda start, end, companies_dict: list(companies_dict.values())[start:end]
     
        #do not send one by one, send batches for performance
        for i in range(0, len(companies), EMBEDDINGS_BATCH_SIZE):
            batch = create_companies_list(i, i + EMBEDDINGS_BATCH_SIZE, companies)
            company_list: List[CompanyModel] = [
                CompanyModel(
                    id=company.id,
                    name=company.name,
                    description=company.description,
                    industries=company.industries,
                    size=company.size
                )
                for company in batch
            ]
            print(f"generating embeddings for {i} to {i+EMBEDDINGS_BATCH_SIZE}")

            await async_client.generate_embeddings(company_list=company_list)
            
            await websocket.send_text(f"generated embeddings for {i} to {i+EMBEDDINGS_BATCH_SIZE}")

        await websocket.send_text("done")
        
        
    except WebSocketDisconnect:
        pass



@app.get("/similar-companies")
async def get_similar_companies(company_id: str, async_client = Depends(get_embedding_async_client)):
    similar_companies = await async_client.get_similar_companies(company_id)
    return {"similar_companies": similar_companies}
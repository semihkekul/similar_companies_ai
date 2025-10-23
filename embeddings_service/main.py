from fastapi import FastAPI, HTTPException
import os
import json
from .llm_factory import LLMFactory, LLMAdapter, generate_company_prompt
from pathlib import Path
from typing import List
from .vector_database_factory  import VectorDatabaseAdapter, VectorDatabaseFactory
from fastapi import Request, Depends
import asyncio
import concurrent.futures
from model.company_model import CompanyModel
from multiprocessing import Manager

LLM_TYPE = os.getenv("LLM_TYPE", "ollama")
VECTOR_DATABASE_TYPE = os.getenv("VECTOR_DATABASE_TYPE", "chroma")

llm_instance : LLMAdapter = LLMFactory().build(LLM_TYPE)
vector_database_instance: VectorDatabaseAdapter = VectorDatabaseFactory().build(VECTOR_DATABASE_TYPE) 


def get_vector_database():
    return vector_database_instance

def get_llm():
    return llm_instance

app = FastAPI(title="Embeddings Service")

@app.post("/generate-embeddings")
async def generate_embeddings(companies: List[CompanyModel], vector_database = Depends(get_vector_database), llm = Depends(get_llm)):
    

     # create the folder for embeddings files
        
    embeddings_folder = Path("embeddings").joinpath( llm.model())

    embeddings_folder.mkdir(parents=True, exist_ok=True)


    # for company in companies:
    #     embeddings_path = embeddings_folder.joinpath(f"{company.id}.json")
    #     if not os.path.exists(embeddings_path):
    #         embeddings: List[float] = await llm.generate_embeddings(company)

    #         output = {
    #                    "company_id": company.id,
    #                    "embeddings": embeddings
    #         }        
    #         with open(embeddings_path, "w") as f:
    #             json.dump(output, f)  

    #         vector_database.set_embeddings_by_id(str(company.id), embeddings)



    def process_company(company: CompanyModel):
        # each embedding have ist own path like [project path]/[llm mode]/[company id].json
        embeddings_path = embeddings_folder.joinpath(f"{company.id}.json")


        # creating embeddings is expensive operation so if embeddings exists do not recreate
        if not os.path.exists(embeddings_path):
            
            # llm.generate_embeddings is async, so we need to run it in the event loop
            embeddings = asyncio.run(llm.generate_embeddings(company))

            

            
            output = {
                    "company_id": company.id,
                    "embeddings": embeddings
            }        
            with open(embeddings_path, "w") as f:
                json.dump(output, f)    


            vector_database.set_embeddings_by_id(str(company.id), embeddings)

        else:
            print(f"{embeddings_path} exists!")    
    
    # run the process_company() in a threadpool: local tests show 10x faster
    with concurrent.futures.ThreadPoolExecutor() as executor:
        executor.map(process_company, companies)


    executor.shutdown(wait=True)


    return {"message":"embeddings are generated!"}
    
@app.get("/get-similar")
async def get_similar_companies(company_id: int, vector_database = Depends(get_vector_database), llm = Depends(get_llm)):
    embeddings = vector_database.get_embeddings_by_id(str(company_id)) 
    if embeddings is None:
        raise HTTPException(status_code=404, detail="Embeddings not found")
    
    similar_companies = vector_database.get_similar_objects(str(company_id), embeddings)

    return {"company_id": company_id, "similar_companies": similar_companies}
  







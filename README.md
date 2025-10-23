# Get Similar Companies

## System design

![System Design Diagram](./docs/architecture.png)

## How to run
- Clone this repo.
- Run a local **ollama** possibly with **nomic-embed-text** model (configuration possible via docker compose) or put open api secret key to `[project_root]/secrets/openai_api_key.txt`
- In order to with a ready to go system:
    - Download and unzip embeddings data  [nomic-embed-text.zip](https://drive.google.com/file/d/10doCsudayjWgZgMAMDYC825uEPVkwKsm/view?usp=sharing) and unzip it inside the `[project_root]/embeddings/`.
    - Download and unzip vector db  [vector_db.zip](https://drive.google.com/file/d/1ZLmpawy2gtLgEWXR5xBJb4xyBVvJwHt-/view?usp=sharing) and unzip it inside the `[project_root]/chroma_data/`.
- Run **docker engine**



# ! Heads up: if you change the `LLM_TYPE` or `LLM_MODEL` please also change the `COLLECTION_NAME`, otherwise there will be a mitsmatch in the vector sizes

### Docker compose configuration

```yaml
COLLECTION_NAME : company_embeddings
OLLAMA_LLM_ENDPOINT: "http://localhost:11434/api"   # api address for ollama
OLLAMA_LLM_MODEL: "nomic-embed-text"                # the model 
OPENAPI_LLM_ENDPOINT: "https://api.openai.com/v1"   # api address for openapi
OPENAPI_LLM_MODEL: "text-embedding-ada-002"         # the model
LLM_TYPE: "ollama"                                  # ollama or openapi
                                                    # when openapi do not forget to provide api_key
SIMILAR_THRESHOLD: 0.25                             # this is for the threshold for max cosine distance
TOP_K: 10                                           # max number of similar companies returned
```

- Run following commands in a terminal in this repo's root directory.

```bash
docker compose up --build
```
![Containers](./docs/containers.png)

## GUI
avaliable at this address `http://127.0.0.1:8080/`

![GUI](./docs/gui.png)

- If you downloaded vector_db and embeddings data, `generate embeddings` will only read the csv files and will not make any generation or database updates.
    - This will connect to backend using *websocket*. Websockets are choosen because this operation takes time and informing client about the process is crucial
- When embedding generation done you will be notified and websocket will be closed.
- Enter a company id and click to  `get similar companies` . This will send a rest request to backend a list of similar companies will be returned

## Endpoints

### Generate Embeddings
This is a websocket connection: `ws://localhost:9090/generate-embeddings`
- After connection succeeds send text `"start"`.
- You will receive texts informing about the process `"generated embeddings for 0 to 100"`  this means first 100 out of 24000 company are done processing
- Wait for the text `"done"`

### Get similar companies

#### GET /similar-companies?company_id={company_id}

This is a REST connection: `127.0.0.1:9090/similar-companies?company_id=1009`

#### Sample reponse

```json
{
    "similar_companies": {
        "company_id": 1009,
        "similar_companies": [
            {
                "id": "1025",
                "distance": 0.19432592
            },
            {
                "id": "1033",
                "distance": 0.24140322
            }
        ]
    }
}
```


## unit tests
- make sure requirements_pytest.txt is installed
- go to project root and run

```bash
pytest -v
```

- observe:

```bash
> tests/test_backend_main.py::test_get_similar_companies  PASSED 
> tests/test_embeddings_main.py::test_get_similar_companies PASSED
```


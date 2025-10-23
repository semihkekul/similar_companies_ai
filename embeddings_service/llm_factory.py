from abc import ABC, abstractmethod
from get_docker_secret import get_docker_secret
import os
import requests
from model.company_model import CompanyModel

def generate_company_prompt(company: CompanyModel):
    if not company:
        return None

    result = ""

    if company.description:
        description = company.description
        if company.name:
            description = description.replace(company.name, "the company")
        result = f"Company describes itself as {description}."

    if company.industries:
        result += f" The company works in {', '.join(company.industries)} industries."

    if company.specialities:
        result += f" The company's specialities include {', '.join(company.specialities)}."

    if company.size:
        result += f" Size of the company is {company.size}."

    return result.strip()

class LLMAdapter(ABC):
    def __init__(self, endpoint: str, model: str, api_key:str = None):
        self._endpoint = endpoint
        self._model : str = model
        self._api_key = api_key

    @abstractmethod
    async def generate_embeddings(self, prompt: str):
        pass

    def model(self) -> str: 
        return self._model

class OpenAPIAdapter(LLMAdapter):

    def __init__(self):
        super().__init__(os.getenv("OPENAPI_LLM_ENDPOINT", "https://api.openai.com/v1"),  
                            os.getenv("OPENAPI_LLM_MODEL", "nomic-embed-text"),
                            get_docker_secret("openai_api_key", default="")
                            )

    async def generate_embeddings(self, company: CompanyModel) -> str:
        input = generate_company_prompt(company)

        headers = {
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json"
            }
        data = {
            "model": self._model,
            "input": input,
        }
        
        try:
            response = requests.post(f"{self._endpoint}/embeddings", json=data, headers=headers)
            response.raise_for_status()

            if response.status_code == 200:
                result = response.json()["data"][0]["embedding"]
                print(response.json()["usage"])
                return result
            else: 
                print("Error:", response.status_code, response.text)
                return ""
        except Exception as e:
            return f"Error generating response: {e}"

class OllamaAdapter(LLMAdapter):

    def __init__(self):
        super().__init__(os.getenv("OLLAMA_LLM_ENDPOINT", "http://localhost:11434/api"),
                         os.getenv("OLLAMA_LLM_MODEL", "nomic-embed-text")    
                        )

    async def generate_embeddings(self, company):
        
        prompt = generate_company_prompt(company)

        headers = {"Content-Type": "application/json"}
        data = {
            "model": self._model,
            "prompt": prompt
        }
        try:
            response = requests.post(f"{self._endpoint}/embeddings", json=data, headers=headers)
            response.raise_for_status()
            result = response.json()['embedding']
            return result
        except Exception as e:
            return f"Error generating response: {e}"

class LLMFactory:
    def __init__(self):
       pass

    def build(self, llm_type: str) -> LLMAdapter:
        if llm_type == "deepseek":
            raise NotImplementedError("deepseek adapter is not implemented")   
        elif llm_type == "openapi":
            return OpenAPIAdapter()
        elif llm_type == "ollama":
            return OllamaAdapter()
        else:
            raise Exception(f"Unknown llm type [{llm_type}]")
  
       

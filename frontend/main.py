from typing import List
from nicegui import run, ui, Client
import requests
import os
import asyncio
import websockets

company_id = ""
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:9090")


def notify(message: str) -> None:
    for client in Client.instances.values():
        if not client.has_socket_connection:
            continue
        with client:
            ui.notify(message)

async def websocket_generate_embeddings():
    def notify_message(msg: str):
        ui.notify(f"WebSocket: {msg}")
    try:
        async with websockets.connect(f"{BACKEND_URL.replace('http', 'ws')}/generate-embeddings") as websocket:
            await websocket.send("start")
            while True:
                message = await websocket.recv()
            
                notify(message)

                if message == "done":
                    break
    except Exception as e:
        notify(f"WebSocket error: {e}")

def generate_embeddings():
    ui.notify("Creating embeddings via WebSocket...")
    asyncio.create_task(websocket_generate_embeddings())
    

def get_similar_companies(id: str) -> List[str]:
    ui.notify(f"Finding similar companies to: {id}")
    
    response = requests.get(f"{BACKEND_URL}/similar-companies", params={"company_id": id})
    if response.status_code == 200:
        return response.json().get("similar_companies", [])
    else:
        ui.notify(f"Error: {response.status_code} {response.text}")
        return []
    
def update_company_id(e):
    global company_id
    company_id = e.value

company_label = None

def handle_get_similar():
    global company_label
    if company_id:
        if company_label:
            company_label.delete()
        similar = get_similar_companies(company_id)
        company_label = ui.label(f"{len(similar['similar_companies'])}  companies found: {similar['similar_companies']}") 
        ui.notify(f"Found {len(similar['similar_companies'])} similar companies for {company_id}")
    else:
        ui.notify("Please enter a company id first")

ui.button('Generate Embeddings', on_click=generate_embeddings)

ui.input(
    label='Company id',
    placeholder='Enter company id...',
    on_change=update_company_id
)

ui.button('Get Similar Companies', on_click=handle_get_similar)  

ui.run()
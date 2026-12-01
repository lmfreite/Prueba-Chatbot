from contextlib import asynccontextmanager
from dataclasses import dataclass

from fastapi import FastAPI, HTTPException, Request
from enum import Enum

import httpx
from pydantic import BaseModel

BASE_URL = "https://dummyjson.com"
MENU = "Menú:\n1) Mis productos\2)Asesor"

class Estado(str, Enum):
    INICIO = "INICIO"
    MENU = "MENU"
    ESPERANDO_ID = "ESPERANDO_ID"
    ESPERANDO_VALIDACION = "ESPERANDO_VALIDACION"

class Mensaje(BaseModel):
    de: str
    messageId: str
    name: str
    type: str
    text: str
    
    class Config:
        fields = {"de_": "de"}

@dataclass
class Conversacion:
    estado = Estado = Estado.INICIO
    cliente_id = int = None
    anio_nacimiento = str = None
    intentos = int = 0

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=httpx.Timeout(5.0)
    ) as client:
        app.state.http =client
        yield


app = FastAPI(lifespan=lifespan)

def enmascarar(telefono:str):
    if len(telefono) <=8:
        return "*" * len(telefono)
    
    return telefono[:5] + "*" * (len(telefono)-8) + telefono[-3:]


def riniciar(conversacion: Conversacion, estado:Estado) ->None:
    conversacion.estado = estado
    conversacion.cliente_id = None
    conversacion.anio_nacimiento = None
    conversacion.intentos = 0
    
def error_api(conversacion: Conversacion) -> str:
    riniciar(conversacion, Estado.MENU)
    return (
        "No es posible consultar la informacion en este momento. "
        f"Intentalo mas tarde.\n{MENU}"
    )




@app.post("/api/mensajes")
async def recibir_mensajes(request: Request, mensaje:dict):
    telefono = mensaje.get("de")
    message_id= mensaje.get("messageId")
    
    if not isinstance(telefono,str) or not telefono.strip():
        raise HTTPException(status_code=400, detail="Falta de")
    
    if not isinstance(message_id,str) or not message_id.strip():
            raise HTTPException(status_code=400, detail="Falta messageId")
    
    telefono = telefono.strip()
    message_id = message_id.strip()
    telefono_oculto = enmascarar(telefono)
    
    clave = (telefono, message_id)
    
    
    
    return {"Hello": "World"}


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles 

from database import engine
import models 
from routers import auth, users, vault

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Secure Vault Application")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"], 
)

# 2. Plug in your API routers FIRST
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(vault.router)


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
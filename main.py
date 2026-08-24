from fastapi import FastAPI
from db.database import Base, engine
from models.Club import Club
from models.ClubMember import ClubMember
from models.Activity import ClubActivity
from models.User import User
from routers import auth, users
from routers import club, activities

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(club.router)
app.include_router(activities.router)

@app.get("/")
def root():
    return {"message": "Chào mọi người nhé"}

@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }
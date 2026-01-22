from fastapi import FastAPI
from app.database import Base, engine
from app.routers import auth_router, meetings_router, approvals_router
from app.scheduler import start_scheduler

Base.metadata.create_all(bind=engine)

app = FastAPI(title="MeetOps AI Backend")

app.include_router(auth_router)
app.include_router(meetings_router)
app.include_router(approvals_router)

@app.on_event("startup")
def startup_event():
    start_scheduler()

@app.get("/")
def root():
    return {"status": "ok", "service": "MeetOps AI Backend"}

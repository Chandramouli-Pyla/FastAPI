from fastapi import FastAPI
from database import engine, Base
from routers import todos, auth, user

app = FastAPI()

@app.get("/healthy")
def health_check():
    return {"status": "Healthy "}

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(user.router)
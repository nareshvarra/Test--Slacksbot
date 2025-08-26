from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="FastAPI ↔ Slack Demo")

@app.get("/ping")
def ping():
    return {"ok": True, "source": "fastapi", "message": "pong"}

class SumIn(BaseModel):
    a: float
    b: float

@app.post("/sum")
def sum_(body: SumIn):
    return {"a": body.a, "b": body.b, "sum": body.a + body.b}

@app.get("/hello/{name}")
def hello(name: str, title: str | None = None):
    greeting = f"Hello, {name}" + (f" ({title})" if title else "")
    return {"greeting": greeting}

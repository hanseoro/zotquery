from fastapi import FastAPI

app = FastAPI(title="ZotQuery")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

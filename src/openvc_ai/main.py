import uvicorn

if __name__ == "__main__":
    uvicorn.run("openvc_ai.api.app:app", host="0.0.0.0", port=8080, reload=True)

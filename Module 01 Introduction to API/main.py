from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def hello():
    return "Hello World from home page"

@app.get("/about")
def abput():
    return "Hello from about page"

@app.get("/me")
def me():
    return "I'm Mehadi Hasan"
from fastapi import FastAPI
app = FastAPI()
@app.get("/")
async def root():
   erland foreverblooming return {"message": "test"}


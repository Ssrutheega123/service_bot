from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
import os
from graph import get_graph
load_dotenv()
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import save_message

app=FastAPI(title="AgenticAI Support Bot")
app.mount("/static",StaticFiles(directory="static"),name="static")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MessageRequest(BaseModel):
    message:str

@app.get("/")
async def get_index():
    return FileResponse("static/index.html")


@app.post("/chat")
async def chat(request:MessageRequest):
    graph = get_graph()
    thread_id = "default_user"
    await save_message(thread_id,"user",request.message)
    # Convert string message to list of HumanMessage objects
    messages = [HumanMessage(content=request.message)]
    response=graph.invoke({"messages":[HumanMessage(content=request.message)]})
    await save_message(thread_id,"assistant",response["messages"][-1].content)
    return {"response": response["messages"][-1].content}

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=8080,reload=True)
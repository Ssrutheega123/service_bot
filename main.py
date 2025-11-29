from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
import os
from graph import get_graph
load_dotenv()

app=FastAPI(title="AgenticAI Support Bot")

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
def root():
    return {"message":"welcome to agenticAI support bot API"}

@app.post("/chat")
def chat(request:MessageRequest):
    graph = get_graph()
    # Convert string message to list of HumanMessage objects
    messages = [HumanMessage(content=request.message)]
    response=graph.invoke({"messages":request.message})
    messages = response["messages"]
    classification = messages[-2].content if len(messages) >= 2 else None
    final_response = messages[-1].content
    return {
        "classification": classification,
        "response": final_response
    }

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=8080,reload=True)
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
async def chat(request: MessageRequest):
    try:
        graph = get_graph()
        # In a real app, you might generate a unique ID per user session
        thread_id = "user_session_001" 
        
        # 1. Save the incoming user message to MongoDB
        await save_message(thread_id, "user", request.message)
        
        # 2. Invoke the graph 
        # We pass the input as a list of HumanMessages to match your State definition
        response = graph.invoke({"messages": [HumanMessage(content=request.message)]})
        
        # 3. Extract the full message history from the response
        output_messages = response["messages"]
        
        # The final AI response is always the last message
        final_bot_text = output_messages[-1].content
        
        # The classification (e.g., "billing_node") is usually the 
        # message immediately before the final response in your architecture
        classification = "General"
        if len(output_messages) >= 2:
            # This captures the output from the interface_node/router
            classification = output_messages[-2].content 

        # 4. Save the bot's response WITH the classification to MongoDB
        await save_message(
            thread_id=thread_id,
            role="assistant",
            content=final_bot_text,
            classification=classification
        )
        
        return {
            "classification": classification,
            "response": final_bot_text
        }
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=8080,reload=True)
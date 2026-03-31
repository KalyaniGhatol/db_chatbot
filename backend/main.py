from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
from database import init_db, search_columns

load_dotenv()

app = FastAPI()

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class ChatCompletionRequest(BaseModel):
    messages: list[dict]

def get_column_info(column_name: str):
    results = search_columns(column_name)
    if not results:
        return json.dumps({"status": "error", "message": f"No data found for column '{column_name}'."})
    return json.dumps({"status": "success", "data": results})

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_column_info",
            "description": "Get metadata regarding a database column, including table_name, data_type, length, numeric_scale, and description.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column_name": {
                        "type": "string",
                        "description": "The name of the database column to look up."
                    }
                },
                "required": ["column_name"]
            }
        }
    }
]

@app.post("/api/chat")
def chat(request: ChatCompletionRequest):
    try:
        messages = request.messages
        
        # Inject our system prompt
        system_prompt = {"role": "system", "content": "You are a helpful Data Dictionary assistant. You have access to a tool to look up database column metadata. If the user asks about a column, use the tool. Provide clear, structured responses."}
        
        if not messages or messages[0].get("role") != "system":
            messages.insert(0, system_prompt)

        response = client.chat.completions.create(
            # Switch to a stronger model like 4o since the key provided might support it or use 3.5-turbo
            model="gpt-3.5-turbo",
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        
        message_obj = response.choices[0].message
        
        if message_obj.tool_calls:
            messages.append(message_obj.model_dump())
            for tool_call in message_obj.tool_calls:
                if tool_call.function.name == "get_column_info":
                    args = json.loads(tool_call.function.arguments)
                    function_response = get_column_info(args.get("column_name"))
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": "get_column_info",
                        "content": function_response,
                    })
                    
            second_response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
            )
            return {"message": second_response.choices[0].message.content}

        return {"message": message_obj.content}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

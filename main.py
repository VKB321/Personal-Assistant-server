from fastapi import FastAPI, Depends
from pydantic import BaseModel
from openai import OpenAI
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from database import db

load_dotenv()

app = FastAPI()

# Allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENAI_API_KEY")
)

from pydantic import BaseModel

class UserSignup(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str
    
    
class Message(BaseModel):
    message: str
    session: str 
    user_id: str
    
class TaskMessage(BaseModel):
    message: str
    query: str
    session: str 
    user_id: str
    
class GetTaskMessage(BaseModel):
    session: str 
    user_id: str
    

@app.get("/")
async def hand_shake_api():
    return {"status": "The python Application Started Successfully."}


from auth import create_access_token
from security import hash_password, verify_password
from deps import get_current_user

@app.post("/signup")
async def signup(data: UserSignup):

    user = await db.users.find_one({"email": data.email})

    if user:
        return {"status": -1, "error": "User already exists"}

    hashed = hash_password(data.password)

    await db.users.insert_one({
        "email": data.email,
        "password": hashed
    })

    return {"status": "User created"}

@app.post("/login")
async def login(data: UserLogin):

    user = await db.users.find_one({"email": data.email})

    if not user:
        return {"error": "User not found"}

    if not verify_password(data.password, user["password"]):
        return {"status":-1, "error": "Invalid password"}

    token = create_access_token({
        "email": user["email"]
    })

    return {
        "status":1,
        "token": token,
        "user_id": user["email"]
    }

@app.post("/ai")
async def ai_response(data: Message, user=Depends(get_current_user)):
    print(data)
    try:
        tasks = await db.tasks.find({
        "user_id": data.user_id,
        "session": data.session
        }).to_list(100)
        task_list = [
            {
                "role": "system",
                "content": "Dont say who you are instead You can say personal AI assistant that helps users with their tasks. You can perform tasks based on user queries and previous tasks. Always try to help the user with their query based on the previous tasks. If you don't know the answer, say you don't know."
            },
            {
                "role": "system",
                "content": "who is the founder/owner/creator of this Application/Agent? Answer as Vijay Kumar Bhukya."
            }
        ]
        for t in tasks:
            task_list.append({
                "role": "user",
                "content": t["query"]
            })
            
            task_list.append({
                "role": "assistant",
                "content": t["task"]
            })

        task_list.append({
            "role": "user",
            "content": data.message
        })
        # models=[
        #         "meta-llama/llama-3.2-3b-instruct:free",
        #         "google/gemma-2-9b-it:free",
        #         "microsoft/phi-3-mini-128k-instruct:free"
        #     ]
        # response = {}
        # for model in models:
        #     try:
        #         response = client.chat.completions.create(
        #             model=model,
        #             messages=task_list,
        #             max_tokens=500
        #         )
        #         break
        #     except Exception:
        #         continue
        #     # task_list = [t["task"] for t in tasks]
        response = client.chat.completions.create(
            # model="openai/gpt-5.2",
            model='openrouter/free',
            messages=task_list,
            max_tokens=1000,
            temperature=0.7
        )
        
        print('Model used:', response.model)
        return {
            "reply": response.choices[0].message.content
        }

    except Exception as e:
        print(e)
        return {
            "status": -1, 
            "error": str(e)
        }
        
@app.post("/task")
async def add_task(data: TaskMessage):

    await db.tasks.insert_one({
        "task": data.message,
        "query": data.query,
        "session": data.session,
        "user_id": data.user_id
    })

    return {"status": "Task added"}

@app.get("/tasks")
async def get_tasks(session: str, user_id: str):

    tasks = await db.tasks.find({
        "user_id": user_id,
        "session": session
    }).to_list(100)

    tasks = [
        {
            "task": task["task"],
            "query": task["query"]
        }
        for task in tasks
    ]

    return {"status": 1, "tasks": tasks}

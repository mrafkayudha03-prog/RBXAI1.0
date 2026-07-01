from fastapi import FastAPI
from pydantic import BaseModel
import random
import json
import os

app = FastAPI()

class ChatRequest(BaseModel):
    username: str
    message: str

if not os.path.exists("memory.json"):
    with open("memory.json", "w") as f:
        json.dump({"players": {}}, f)

hello_replies = [
    "Halo!",
    "Hai!",
    "Hey!",
    "Senang bertemu denganmu!"
]

unknown_replies = [
    "Aku belum tahu jawabannya.",
    "Aku masih belajar.",
    "Menarik, ceritakan lebih lanjut.",
    "Aku belum mengerti pertanyaan itu."
]

@app.get("/")
def home():
    return {"message": "RBXAI1.0 Online!"}


@app.post("/chat")
def chat(data: ChatRequest):
    username = data.username
    message = data.message
    msg = message.lower()

    with open("memory.json", "r") as f:
        memory = json.load(f)

    if username not in memory["players"]:
        memory["players"][username] = {
            "messages": [],
            "likes": [],
            "nickname": None
        }

    player = memory["players"][username]

    if "messages" not in player:
        player["messages"] = []

    if "likes" not in player:
        player["likes"] = []

    if "nickname" not in player:
        player["nickname"] = None

    player["messages"].append(message)

    if len(player["messages"]) > 20:
        player["messages"].pop(0)

    # ===== PROSES PESAN =====

    if msg.startswith("aku suka "):
        thing = message[9:].strip()
        player["likes"].append(thing)
        reply = f"Oke, aku akan mengingat bahwa kamu suka {thing}."

    elif msg == "apa yang aku suka":
        if player["likes"]:
            reply = "Kamu suka " + ", ".join(player["likes"]) + "."
        else:
            reply = "Aku belum tahu apa yang kamu suka."

    elif msg.startswith("panggil aku "):
        nickname = message[12:].strip()
        player["nickname"] = nickname
        reply = f"Oke, mulai sekarang aku akan memanggilmu {nickname}."

    elif msg == "siapa aku":
        if player["nickname"]:
            reply = (
                f"Kamu adalah {username}, "
                f"dan kamu ingin dipanggil {player['nickname']}."
            )
        else:
            reply = f"Kamu adalah {username}."

    elif msg == "pesan terakhirku":
        messages = player["messages"]

        if len(messages) >= 2:
            reply = f"Pesan terakhirmu adalah: {messages[-2]}"
        else:
            reply = "Kamu belum punya pesan sebelumnya."

    elif msg == "ingat percakapanku":
        if player["messages"]:
            reply = "Pesanmu:\n" + "\n".join(player["messages"])
        else:
            reply = "Belum ada percakapan."

    elif msg in ["halo", "hai", "hello"]:
        if player["nickname"]:
            reply = (
                f"{random.choice(hello_replies)} "
                f"{player['nickname']}!"
            )
        else:
            reply = random.choice(hello_replies)

    else:
        reply = random.choice(unknown_replies)

    with open("memory.json", "w") as f:
        json.dump(memory, f, indent=2)

    return {
        "reply": reply
    }

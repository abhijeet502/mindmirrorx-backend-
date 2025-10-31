from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import sqlite3, time, re
from typing import Dict

app = FastAPI(title="MindMirror X Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

POSITIVE = {"happy","good","amazing","great","love","excited","hope","calm","peace","joy","relieved","grateful","proud","inspired","fine","curious","optimistic"}
NEGATIVE = {"sad","angry","mad","tired","anxious","scared","depressed","hate","lonely","worried","upset","bored","stressed","nervous","frustrated"}

conn = sqlite3.connect("memories.db", check_same_thread=False)
c = conn.cursor()
c.execute("""CREATE TABLE IF NOT EXISTS memories(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  text TEXT,
  score INTEGER,
  ts INTEGER
)""")
conn.commit()

def score_text(text:str)->int:
    t=text.lower()
    words=re.findall(r"\w+",t)
    s=0
    for w in words:
        if w in POSITIVE: s+=2
        if w in NEGATIVE: s-=2
    if "!" in text: s+=1
    if "?" in text: s-=1
    s=max(-12,min(12,s))
    return int(round((s+12)/24*100))

def color_for(score:int)->str:
    if score>=65:return "#FF8FB1"
    if score>=45:return "#8AD0FF"
    if score>=30:return "#BFE8FF"
    return "#274156"

def reply_for(score:int)->str:
    if score>75:return "That's lovely. Keep that warmth with you."
    if score>60:return "Nice energy — carry it forward."
    if score>45:return "You're balanced. A quiet moment might help."
    if score>30:return "I'm sensing some heaviness. Breathe slowly with me."
    return "I'm here with you. It's okay to feel this way."

@app.post("/analyze")
async def analyze(payload:Dict):
    text=payload.get("text","")
    if not text.strip():
        return JSONResponse({"error":"no text"},status_code=400)
    score=score_text(text)
    color=color_for(score)
    rep=reply_for(score)
    return {"score":score,"color":color,"reply":rep,"text":text}

@app.post("/memories")
async def save_memory(payload:Dict):
    text=payload.get("text","")
    score=int(payload.get("score",50))
    ts=int(time.time())
    if not text:
        return JSONResponse({"error":"no text"},status_code=400)
    c.execute("INSERT INTO memories(text,score,ts) VALUES(?,?,?)",(text,score,ts))
    conn.commit()
    return {"ok":True}

@app.get("/memories")
async def get_memories():
    c.execute("SELECT id,text,score,ts FROM memories ORDER BY id DESC LIMIT 100")
    rows=c.fetchall()
    return {"memories":[{"id":r[0],"text":r[1],"score":r[2],"ts":r[3]} for r in rows]}

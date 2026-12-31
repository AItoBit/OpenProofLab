"""OpenProofLab single-process server."""
import json, os, sqlite3, re
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="OpenProofLab")
db = sqlite3.connect(os.getenv("LAB_DB", "atlas.sqlite"), check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, body TEXT)")
accounts = json.loads(os.getenv("LAB_USERS", "{}"))


def require(condition, code=403):
    if not condition:
        raise HTTPException(code)


def identity(authorization: str = Header("")):
    if not authorization:
        return "", "guest"
    require(authorization.startswith("Bearer ") and authorization[7:] in accounts, 401)
    return accounts[authorization[7:]]


class Entry(BaseModel):
    title: str
    field: str
    source: str
    statement: str
    lean: str = ""


def save(i, item):
    db.execute("UPDATE items SET body=? WHERE id=?", (json.dumps(item), i))


@app.get("/")
async def home():
    return FileResponse("index.html")


@app.get("/atlas")
async def atlas(q: str = "", user=Depends(identity)):
    name, role = user
    results = []
    for i, body in db.execute("SELECT id,body FROM items ORDER BY id DESC"):
        x = json.loads(body)
        if x["state"] != "published" and name != x["author"] and role not in ("reviewer", "admin"):
            continue
        if q.casefold() in str(x).casefold():
            results.append(dict(id=i, **x))
    return results


@app.post("/batch")
async def batch(entries: list[Entry], user=Depends(identity)):
    require(user[0])
    require(0 < len(entries) <= 500, 422)
    ids = []
    with db:
        for e in entries:
            require(all(v.strip() for v in (e.title,e.source,e.field,e.statement)),422)
            if not e.lean.strip():
                m = re.fullmatch(r"(\d{1,5})\s*([+*])\s*(\d{1,5})\s*=\s*(\d{1,10})", e.statement.strip())
                require(m,422)
                a, op, b, c = m.groups()
                require((int(a)+int(b) if op=="+" else int(a)*int(b)) == int(c),422)
                e.lean = f"example : ({a} : Nat) {op} {b} = {c} := by decide"
            x = dict(**e.model_dump(), author=user[0], state="submitted", reviews={}, comments=[])
            ids.append(db.execute("INSERT INTO items(body) VALUES(?)",(json.dumps(x),)).lastrowid)
    return ids


@app.post("/entry/{i}/{action}")
async def change(i:int, action:str, note:str="", user=Depends(identity)):
    name, role = user
    require(name)
    with db:
        row = db.execute("SELECT body FROM items WHERE id=?", (i,)).fetchone()
        require(row,404)
        x = json.loads(row[0])
        if action == "comment":
            require(x["state"]=="published" and note.strip())
            x["comments"].append([name,note])
        elif action == "publish":
            require(role=="admin" and x["state"]=="accepted")
            x.update(state="published",release=f"v1-{i}",publisher=name)
        else:
            require(role=="reviewer" and name!=x["author"] and name not in x["reviews"])
            require(x["state"]=="submitted" and action in ("approve","reject") and note.strip())
            x["reviews"][name]=[action,note]
            if action=="reject":
                x["state"]="rejected"
            elif len(x["reviews"])==2:
                x["state"]="accepted"
        save(i,x)
    return x

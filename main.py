from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

notes = [
    {
        "id": 1,
        "title": "Note 1",
        "content": "This is the content of Note 1",
        "tags": ["tag1", "tag2"],
        "learned": True
    },
    {
        "id": 2,
        "title": "Note 2",
        "content": "This is the content of Note 2",
        "tags": ["tag2", "tag3"],
        "learned": False
    },
    {
        "id": 3,
        "title": "Note 3",
        "content": "This is the content of Note 3",
        "tags": ["tag3", "tag4"],
        "learned": True
    },
    {
        "id": 4,
        "title": "Note 4",
        "content": "This is the content of Note 4",
        "tags": ["tag4", "tag5"],
        "learned": False
    }

]


class Note(BaseModel):
    title: str
    content: str
    tags: list[str] = []
    learned: bool = False

class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    tags: list[str] | None = None
    learned: bool | None = None


@app.get("/")
def root():
    return {"Hello": "World"}


@app.get("/notes")
def get_notes(tag: str | None = None, learned: bool | None = None):
    result = []
    for note in notes:
        if tag and tag not in note["tags"]:
            continue
        if learned is not None and note["learned"] != learned:
            continue
        result.append(note)
    return result


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    for note in notes:
        if note["id"] == note_id:
            return note
    raise HTTPException(status_code=404, detail="Note not found")


@app.post("/notes", status_code=201)
def create_note(note: Note):
    for existing in notes:
        if existing["title"].lower() == note.title.lower():
            raise HTTPException(status_code=409, detail="Note with this title already exists")
    new_id = 1
    for existing in notes:
        if existing["id"] >= new_id:
            new_id = existing["id"] + 1


    new_note = {
        "id": new_id}
    new_note.update(note.model_dump())
    notes.append(new_note)
    return new_note

@app.patch("/notes/{note_id}")
def update_note(note_id: int, note_update: NoteUpdate):
    for i, note in enumerate(notes):
        if note["id"] == note_id:
            updated_note = note.copy()
            updated_note.update(note_update.model_dump(exclude_unset=True))
            notes[i] = updated_note
            return updated_note
    raise HTTPException(status_code=404, detail="Note not found")

@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    for note in notes:
        if note["id"] == note_id:
            notes.remove(note)
            return
    raise HTTPException(status_code=404, detail="Note not found")
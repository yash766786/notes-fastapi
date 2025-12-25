from fastapi import APIRouter, Depends
from app.database import notes_collection
from app.schemas import NoteCreate, NoteUpdate
from app.routes.user import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/notes", tags=["Notes"])

@router.post("/")
async def create_note(note: NoteCreate, user=Depends(get_current_user)):
    data = {
        "title": note.title,
        "description": note.description,
        "user_id": str(user["_id"])
    }
    await notes_collection.insert_one(data)
    return {"msg": "Note created"}

@router.get("/")
async def get_notes(user=Depends(get_current_user)):
    notes = await notes_collection.find(
        {"user_id": str(user["_id"])}
    ).to_list(100)
    return notes

@router.put("/{note_id}")
async def update_note(note_id: str, note: NoteUpdate):
    await notes_collection.update_one(
        {"_id": ObjectId(note_id)},
        {"$set": note.dict(exclude_unset=True)}
    )
    return {"msg": "Note updated"}

@router.delete("/{note_id}")
async def delete_note(note_id: str):
    await notes_collection.delete_one({"_id": ObjectId(note_id)})
    return {"msg": "Note deleted"}

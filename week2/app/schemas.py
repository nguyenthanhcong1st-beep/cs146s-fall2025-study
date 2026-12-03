from pydantic import BaseModel


# Keep the extraction response compatible with the original checklist.
class ExtractionRequest(BaseModel):
    text: str = ""
    save_note: bool = False


class ExtractedItem(BaseModel):
    id: int
    text: str


class ExtractionResponse(BaseModel):
    note_id: int | None
    items: list[ExtractedItem]


class NoteRequest(BaseModel):
    content: str = ""


class Note(BaseModel):
    id: int
    content: str
    created_at: str | None


class DoneRequest(BaseModel):
    done: bool = True


class DoneResponse(BaseModel):
    id: int
    done: bool


class ActionItem(ExtractedItem):
    note_id: int | None
    done: bool
    created_at: str | None

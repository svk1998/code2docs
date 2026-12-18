"""HTTP endpoints for submitting, querying and reassigning tickets."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.core.service import TicketService

# All ticket endpoints share this prefix.
router = APIRouter(prefix="/tickets")
service: TicketService | None = None


class TicketIn(BaseModel):
    subject: str
    body: str


class ReassignIn(BaseModel):
    team: str


@router.post("")
def create_ticket(payload: TicketIn):
    """Create a ticket and auto-route it to a team."""
    return service.create_ticket(payload.subject, payload.body)


@router.get("/{ticket_id}")
def get_ticket(ticket_id: int):
    ticket = service.get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="ticket not found")
    return ticket


@router.post("/{ticket_id}/reassign")
def reassign(ticket_id: int, payload: ReassignIn):
    return service.reassign(ticket_id, payload.team)


@router.post("/{ticket_id}/close")
def close_ticket(ticket_id: int):
    """Mark a ticket as closed so it is no longer escalated."""
    if not service.close(ticket_id):
        raise HTTPException(status_code=404, detail="ticket not found")
    return {"id": ticket_id, "status": "closed"}

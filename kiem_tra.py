from fastapi import FastAPI, Request, status, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]

app = FastAPI()

class CreateTicket(BaseModel):
    movie_name: str = Field(min_length = 1)
    room_code: str = Field(min_length = 1)
    quantity: int = Field(ge = 1, le = 10)

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    errors: Optional[Any]
    timestamp: str
    path: str

def get_ticket(req: Request, status_code: int, message: str, data: None, errors: None):
    return BaseResponse (
        status_code = status_code,
        message = message,
        data = data,
        errors = errors,
        timestamp = datetime.now().isoformat(),
        path = req.url().path
    )

@app.get('/tickets')
def get_tickets(resquest: Request):
    return get_ticket(resquest, status.HTTP_200_OK, "Lấy danh sách vé thành công!", tickets_db)

@app.post('/tickets', status_code = status.HTTP_201_CREATED)
def create_ticket(ticket: CreateTicket, resquest: Request):
    for t in tickets_db:
        if t['movie_name'] == ticket.movie_name and t['room_code'] == ticket.room_code:
            raise HTTPException (
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = {
                    "message": "Lỗi: Vé xem phim tại phòng chiếu này đã được đặt!",
                    "error": "ERR-CINE-01: Ticket conflict for movie and room combination."
                }
            )
        
    new_ticket = {
        "id": len(tickets_db) + 1, 
        "movie_name": ticket.movie_name, 
        "room_code": ticket.room_code, 
        "quantity": ticket.quantity, 
        "status": "confirmed", 
        "created_at": datetime.now().isoformat()
    }

    tickets_db.append(new_ticket)

    return {
        "statusCode": 201,
        "message": "Đặt vé thành công!",
        "data": new_ticket,
        "error": None,
        "timestamp": datetime.now().isoformat(),
        "path": resquest.url().path
    }

@app.delete('/tickets/{ticket_id}')
def delete_ticket(ticket_id: int, resquest: Request):
    for t in tickets_db:
        if t['id'] == ticket_id:
            tickets_db.remove(t)

            return {
                "statusCode": 200,
                "message": "Hủy vé thành công!",
                "data": None,
                "errors": None,
                "timestamp": datetime.now().isoformat(),
                "path": resquest.url().path
            }
        
    raise HTTPException (
        status_code = status.HTTP_404_NOT_FOUND,
        detail = {
            "message": "Lỗi: Không tìm thấy mã vé yêu cầu!",
            "error": "ERR-CINE-02: Ticket ID does not exist."
        }
    )
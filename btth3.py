from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Literal
app = FastAPI()
rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]
room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class Room(BaseModel):
    code: str
    name: str
    capacity: int
    status: Literal["AVAILABLE", "MAINTENANCE"]

class RoomBooking(BaseModel):
    room_id: int
    class_name: str
    student_count: int
    date: str
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]

@app.post("/rooms")
def create_room(room: Room):
    for r in rooms:
        if r["code"] == room.code:
            raise HTTPException(status_code=400, detail="Room code already exists")
    new_room = room.model_dump()
    new_room["id"] = max([r["id"] for r in rooms], default=0) + 1
    rooms.append(new_room)
    return new_room

@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    min_capacity: Optional[int] = Query(None)
):
    result = rooms
    if keyword:
        result = [
            r for r in result
            if keyword.lower() in r["code"].lower()
            or keyword.lower() in r["name"].lower()
        ]
    if status:
        result = [
            r for r in result
            if r["status"] == status
        ]
    if min_capacity is not None:
        result = [
            r for r in result
            if r["capacity"] >= min_capacity
        ]
    return result

@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room
    raise HTTPException(status_code=404, detail="Room not found")

@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: Room):
    for i in range(len(rooms)):
        if rooms[i]["id"] == room_id:
            for r in rooms:
                if r["code"] == room.code and r["id"] != room_id:
                    raise HTTPException(status_code=400, detail="Room code already exists")
            data = room.model_dump()
            data["id"] = room_id
            rooms[i] = data
            return data
    raise HTTPException(status_code=404, detail="Room not found")

@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for i in range(len(rooms)):
        if rooms[i]["id"] == room_id:
            del rooms[i]
            return {"message": "Room deleted"}
    raise HTTPException(status_code=404, detail="Room not found")

@app.post("/room-bookings")
def create_booking(booking: RoomBooking):
    room = None
    for r in rooms:
        if r["id"] == booking.room_id:
            room = r
            break
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    if room["status"] == "MAINTENANCE":
        raise HTTPException(status_code=400, detail="Room is under maintenance")
    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Room capacity is not enough")
    for b in room_bookings:
        if (
            b["room_id"] == booking.room_id
            and b["date"] == booking.date
            and b["slot"] == booking.slot
        ):
            raise HTTPException(status_code=400, detail="Room already booked")
    new_booking = booking.model_dump()
    new_booking["id"] = max([b["id"] for b in room_bookings], default=0) + 1
    room_bookings.append(new_booking)
    return new_booking

@app.get("/room-bookings")
def get_bookings():
    return room_bookings
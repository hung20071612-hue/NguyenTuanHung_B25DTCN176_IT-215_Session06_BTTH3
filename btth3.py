from fastapi import FastAPI, HTTPException,Path
from pydantic import BaseModel,Field
from typing import Annotated,Optional,Literal
from datetime import date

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



class RoomSchema(BaseModel):
    code: Annotated[str,Field(...,min_length=5)]
    name: Annotated[str,Field(...,min_length=2)]
    capacity: Annotated[int,Field(...,gt=0)]
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"]
    
class BookingSchema(BaseModel):
    room_id: Annotated[int,Field(...,gt=0)]
    class_name: Annotated[str, Field(min_length=2)]
    date: date
    student_count: Annotated[int,Field(...,gt=0)]
    slot: Literal["MORNING", "AFTERNOON", "EVENING"]

app = FastAPI()

@app.post("/room-bookings")
def create_booking(book:BookingSchema):
    room = next((r for r in rooms if r['id'] == book.room_id),None)

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy lớp"
        )
    
    if room['status'] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Lớp học không khả dụng"
        )
    
    if book.student_count > room['capacity']:
        raise HTTPException(
            status_code=400,
            detail="Số học sinh lớn hơn sức chứa của lớp"
        )
    
    for booking in room_bookings:
        if (booking['room_id'] == book.room_id
        and book.date.isoformat() == booking['date']
        and book.slot == booking['slot']):
            raise HTTPException(
                status_code=400,
                detail="Phòng học đã được đặt!"
            )
            
    new_id = max((booking['id'] for booking in room_bookings),default=0)+1
    
    new_booking = {
        "id": new_id,
        **book.model_dump()
    }

    room_bookings.append(new_booking)


    return {
        "msg": "Đã đặt lịch thành công phòng học mới",
        "data": new_booking
    }

	
@app.get("/room-bookings")
def get_room_bookings():
    return room_bookings


@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_capacity: Optional[int] = None
):
    result = rooms

    if keyword:
        result = [
            r for r in result
            if keyword.lower() in r["name"].lower()
            or keyword.lower() in r["code"].lower()
        ]
            
    if status is not None:
        result = [r for r in result if status == r['status']]

    if min_capacity is not None:
        result = [r for r in result if min_capacity <= r['capacity']]

    return result 


@app.post("/rooms")
def create_rooms(room: RoomSchema):
    search_room = next((r for r in rooms if room.code == r['code']),None)

    if search_room:
        raise HTTPException(
            status_code=409,
            detail="Code trùng"
        )
    

    new_id = max((r['id'] for r in rooms),default=0)+1

    rooms.append({
        "id": new_id,
        **room.model_dump()
    })

    return {
        "msg": "Thêm thành công phòng học!",
        "data": rooms[-1]
    }

@app.get("/rooms/{room_id}")
def get_room_detail(room_id: Annotated[int,Path(gt=0)]):
    search_room = next((r for r in rooms if r['id'] == room_id),None)

    if not search_room:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy phòng học!"
        )


    return {
        "msg": "Đã tìm thấy phòng học",
        "data": search_room
    }


@app.put("/rooms/{room_id}")
def get_rooms(room_id: Annotated[int,Path(gt=0)], room_update: RoomSchema):
    search_room = next((r for r in rooms if r['id'] == room_id),None)


    if not search_room:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy phòng học!"
        )
    
    duplicate = next(
    (
        r for r in rooms
        if r["code"] == room_update.code
        and r["id"] != room_id
    ),None
    )

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Code đã tồn tại"
        )
   
    search_room.update(room_update.model_dump())

    return {
        "msg": "Đã cập nhật thành công",
        "data": search_room
}


@app.delete("/rooms/{room_id}")
def get_rooms(room_id: Annotated[int,Path(gt=0)]):
    search_room = next((r for r in rooms if r['id'] == room_id),None)


    if not search_room:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy phòng học!"
        )
    
    rooms.remove(search_room)


    return {
        "msg": "Đã xoá thành công phòng học"
    }

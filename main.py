from fastapi import FastAPI, HTTPException
import httpx
from pydantic import BaseModel, Field
from datetime import datetime
from datetime import date
from uuid import UUID
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="Holiday Booking API Gateway",
    description="API Gateway for the Holiday Booking System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PAYMENT_SERVICE_URL = "https://localhost:7070"
ORDER_SERVICE_URL = "https://localhost:7140"
USER_SERVICE_URL = "http://localhost:8081"
GROUP_SERVICE_URL = "http://localhost:8083"
HOLIDAY_BOOKING_SERVICE_URL = "http://localhost:8082"
TRANSPORT_SERVICE_URL = "http://localhost:8080"
COMMUNICATION_SERVICE_URL = "http://localhost:8087"


@app.get("/")
def root():
    return {
        "message": "Holiday Booking API Gateway is running"
    }

# ORDER MICROSERVICE ENDPOINTS 

class HolidayOrder(BaseModel):
    customerId: str
    destination: str
    hotel: str | None = None
    flight: str | None = None
    transport: str | None = None
    totalPrice: float
    departureDate: datetime

@app.get("/orders", tags=["Orders"])
async def get_orders():
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{ORDER_SERVICE_URL}/api/HolidayOrders"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail="Unable to retrieve orders from Order Service"
        )

    return response.json()

@app.get("/orders/{id}", tags=["Orders"])
async def get_order_by_id(id: str):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{ORDER_SERVICE_URL}/api/HolidayOrders/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail="Order not found"
        )

    return response.json()

@app.post("/orders", tags=["Orders"])
async def create_order(order: HolidayOrder):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.post(
            f"{ORDER_SERVICE_URL}/api/HolidayOrders",
            json=order.model_dump(mode="json")
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
    )

    return response.json()

@app.put("/orders/{id}", tags=["Orders"])
async def update_order(id: str, order: dict):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.put(
            f"{ORDER_SERVICE_URL}/api/HolidayOrders/{id}",
            json=order
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail="Failed to update order"
        )

    return {"message": "Order updated successfully"}

@app.delete("/orders/{id}", tags=["Orders"])
async def delete_order(id: str):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.delete(
            f"{ORDER_SERVICE_URL}/api/HolidayOrders/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail="Failed to delete order"
        )

    return {"message": "Order deleted successfully"}

# PAYMENT MICROSERVICE ENDPOINTS

class Payment(BaseModel):
    orderId: str
    customerId: str
    amount: float
    paymentMethod: str
    paymentStatus: str = "Pending"
    paymentDate: datetime | None = None

@app.get("/payments", tags=["Payments"])
async def get_payments():
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{PAYMENT_SERVICE_URL}/api/HolidayPayments"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail="Unable to retrieve payments from Payment Service"
        )

    return response.json()

@app.get("/payments/{id}", tags=["Payments"])
async def get_payment_by_id(id: str):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{PAYMENT_SERVICE_URL}/api/HolidayPayments/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail="Payment not found"
        )

    return response.json()

@app.post("/payments", tags=["Payments"])
async def create_payment(payment: Payment):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.post(
            f"{PAYMENT_SERVICE_URL}/api/HolidayPayments",
            json=payment.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.put("/payments/{id}", tags=["Payments"])
async def update_payment(id: str, payment: Payment):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.put(
            f"{PAYMENT_SERVICE_URL}/api/HolidayPayments/{id}",
            json=payment.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return {"message": "Payment updated successfully"}

@app.delete("/payments/{id}", tags=["Payments"])
async def delete_payment(id: str):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.delete(
            f"{PAYMENT_SERVICE_URL}/api/HolidayPayments/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return {"message": "Payment deleted successfully"}

# USER ACCOUNT MICROSERVICE ENDPOINTS

class User(BaseModel):
    id: UUID | None = None
    userFName: str
    userLName: str
    dob: date
    email: str
    password: str
    status: bool | None = None
    role: str | None = None

class LoginRequest(BaseModel):
    email: str
    password: str

class DeleteUserRequest(BaseModel):
    email: str
    password: str

class AdminUser(BaseModel):
    id: UUID | None = None
    userFName: str
    userLName: str
    dob: date
    email: str
    password: str
    status: bool | None = None
    role: str | None = None

@app.get("/users", tags=["User Account"])
async def get_users():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{USER_SERVICE_URL}/api/users"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail="Unable to retrieve users from User Account Service"
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.post("/users/createAdmin", tags=["User Account"])
async def create_admin(user: AdminUser):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{USER_SERVICE_URL}/api/users/createAdmin",
            json=user.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.text

@app.get("/users/getById", tags=["User Account"])
async def get_user_by_id(id: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{USER_SERVICE_URL}/api/users/getById",
            params={"id": str(id)}
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return None

    return response.json()

@app.get("/users/getByEmail", tags=["User Account"])
async def get_user_by_email(email: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{USER_SERVICE_URL}/api/users/getByEmail",
            params={"email": email}
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return None

    return response.json()

@app.get("/users/allEmails", tags=["User Account"])
async def get_all_emails():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{USER_SERVICE_URL}/api/users/allEmails"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.post("/users/createAccount", tags=["User Account"])
async def create_account(user: User):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{USER_SERVICE_URL}/api/users/createAccount",
            json=user.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.text

@app.put("/users/signIn", tags=["User Account"])
async def sign_in(user: LoginRequest):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{USER_SERVICE_URL}/api/users/signIn",
            json=user.model_dump()
        )

    if response.status_code not in [200, 202, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.text

@app.put("/users/logOut", tags=["User Account"])
async def log_out(user_id: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{USER_SERVICE_URL}/api/users/logOut",
            json=str(user_id)
        )

    if response.status_code not in [200, 202]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.text

@app.put("/users/modifyAccount", tags=["User Account"])
async def modify_account(user: User):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{USER_SERVICE_URL}/api/users/modifyAccount",
            json=user.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 202]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.text

@app.delete("/users", tags=["User Account"])
async def delete_user(user: DeleteUserRequest):
    async with httpx.AsyncClient() as client:
        response = await client.request(
            "DELETE",
            f"{USER_SERVICE_URL}/api/users",
            json=user.model_dump()
        )

    if response.status_code not in [200, 202, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.text

# GROUP MICROSERVICE ENDPOINTS

class Group(BaseModel):
    groupID: UUID | None = None
    groupName: str
    madeBy: UUID | None = None


class GroupMember(BaseModel):
    memberID: UUID | None = None
    groupID: UUID
    firstName: str
    surname: str
    userEmail: str
    userDOB: date
    passportNumber: str

@app.post("/groups", tags=["Groups"])
async def create_group(group: Group):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GROUP_SERVICE_URL}/api/groups",
            json=group.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/groups", tags=["Groups"])
async def get_groups():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GROUP_SERVICE_URL}/api/groups"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/groups/{id}", tags=["Groups"])
async def get_group(id: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GROUP_SERVICE_URL}/api/groups/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get("/groups/made-by/{userId}", tags=["Groups"])
async def get_groups_by_made_by(userId: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GROUP_SERVICE_URL}/api/groups/made-by/{userId}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/groups/{id}", tags=["Groups"])
async def update_group(id: UUID, group: Group):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{GROUP_SERVICE_URL}/api/groups/{id}",
            json=group.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Group updated successfully"}

    return response.json()


@app.delete("/groups/{id}", tags=["Groups"])
async def delete_group(id: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{GROUP_SERVICE_URL}/api/groups/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Group deleted successfully"}

    return response.json()

@app.post("/group-members", tags=["Group Members"])
async def create_group_member(group_member: GroupMember):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GROUP_SERVICE_URL}/api/group-members",
            json=group_member.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/group-members/group/{groupID}", tags=["Group Members"])
async def get_members_by_group(groupID: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GROUP_SERVICE_URL}/api/group-members/group/{groupID}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/group-members/{memberID}", tags=["Group Members"])
async def get_group_member(memberID: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{GROUP_SERVICE_URL}/api/group-members/{memberID}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/group-members/{memberID}", tags=["Group Members"])
async def update_group_member(
    memberID: UUID,
    group_member: GroupMember
):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{GROUP_SERVICE_URL}/api/group-members/{memberID}",
            json=group_member.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Group member updated successfully"}

    return response.json()


@app.delete("/group-members/{memberID}", tags=["Group Members"])
async def delete_group_member(memberID: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{GROUP_SERVICE_URL}/api/group-members/{memberID}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Group member deleted successfully"}

    return response.json()

# HOLIDAY BOOKING MICROSERVICE ENDPOINTS
# BOOKING

class Booking(BaseModel):
    bookingID: str | None = None
    guestID: str
    hotelID: str
    roomTypeID: str
    checkInDate: date
    checkOutDate: date
    numberOfGuests: int = Field(gt=0)

@app.post("/bookings", tags=["Bookings"])
async def create_booking(booking: Booking):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bookings",
            json=booking.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/bookings", tags=["Bookings"])
async def get_bookings():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bookings"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/bookings/{id}", tags=["Bookings"])
async def get_booking(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bookings/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/bookings/{id}", tags=["Bookings"])
async def update_booking(id: str, booking: Booking):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bookings/{id}",
            json=booking.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Booking updated successfully"}

    return response.json()


@app.delete("/bookings/{id}", tags=["Bookings"])
async def delete_booking(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bookings/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Booking deleted successfully"}

    return response.json()

# HOTEL  ENDPOINTS

class Hotel(BaseModel):
    hotelID: str | None = None
    hotelName: str
    hotelAddress: str
    hotelPostCode: str
    hotelCountry: str
    hotelCity: str
    hotelContactNumber: str
    hotelContactEmail: str
    hotelRating: float = Field(ge=0.0, le=5.0)

@app.post("/hotels", tags=["Hotels"])
async def create_hotel(hotel: Hotel):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/hotels",
            json=hotel.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/hotels", tags=["Hotels"])
async def get_hotels():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/hotels"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/hotels/{id}", tags=["Hotels"])
async def get_hotel(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/hotels/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/hotels/{id}", tags=["Hotels"])
async def update_hotel(id: str, hotel: Hotel):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/hotels/{id}",
            json=hotel.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Hotel updated successfully"}

    return response.json()


@app.delete("/hotels/{id}", tags=["Hotels"])
async def delete_hotel(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/hotels/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Hotel deleted successfully"}

    return response.json()

# GUEST END POINTS

class Guest(BaseModel):
    guestID: str | None = None
    firstName: str
    lastName: str
    email: str
    contactNumber: str

@app.post("/guests", tags=["Guests"])
async def create_guest(guest: Guest):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/guests",
            json=guest.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/guests", tags=["Guests"])
async def get_guests():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/guests"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/guests/{id}", tags=["Guests"])
async def get_guest(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/guests/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/guests/{id}", tags=["Guests"])
async def update_guest(id: str, guest: Guest):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/guests/{id}",
            json=guest.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Guest updated successfully"}

    return response.json()


@app.delete("/guests/{id}", tags=["Guests"])
async def delete_guest(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/guests/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Guest deleted successfully"}

    return response.json()

# ROOM TYPE ENDPOINTS

class RoomType(BaseModel):
    roomTypeID: str | None = None
    hotelID: str
    roomTypeName: str
    capacity: int = Field(gt=0)
    pricePerNight: float = Field(gt=0)
    totalRooms: int = Field(gt=0)

@app.post("/room-types", tags=["Room Types"])
async def create_room_type(room_type: RoomType):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/room-types",
            json=room_type.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/room-types", tags=["Room Types"])
async def get_room_types():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/room-types"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/room-types/{id}", tags=["Room Types"])
async def get_room_type(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/room-types/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/room-types/{id}", tags=["Room Types"])
async def update_room_type(id: str, room_type: RoomType):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/room-types/{id}",
            json=room_type.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Room Type updated successfully"}

    return response.json()


@app.delete("/room-types/{id}", tags=["Room Types"])
async def delete_room_type(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/room-types/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Room Type deleted successfully"}

    return response.json()

# BED ENDPOINTS

class Bed(BaseModel):
    bedID: str | None = None
    roomTypeID: str
    bedType: str
    quantity: int = Field(gt=0)

@app.post("/beds", tags=["Beds"])
async def create_bed(bed: Bed):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bed",
            json=bed.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/beds", tags=["Beds"])
async def get_beds():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bed"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()


@app.get("/beds/{id}", tags=["Beds"])
async def get_bed(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bed/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.put("/beds/{id}", tags=["Beds"])
async def update_bed(id: str, bed: Bed):
    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bed/{id}",
            json=bed.model_dump(mode="json", exclude_none=True)
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Bed updated successfully"}

    return response.json()


@app.delete("/beds/{id}", tags=["Beds"])
async def delete_bed(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/bed/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Bed deleted successfully"}

    return response.json()

# SEARCG ENDPOINTS

class Search(BaseModel):
    location: str
    checkInDate: date
    checkOutDate: date
    numberOfPeople: int = Field(gt=0)

@app.post("/search", tags=["Search"])
async def search_hotels(search: Search):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HOLIDAY_BOOKING_SERVICE_URL}/api/search",
            json=search.model_dump(mode="json")
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

# TRANSPORT  ENDPOINTS
# FLIGHTS ENDPOINTS

class Flight(BaseModel):
    id: str | None = None
    flightNumber: str
    airline: str
    departure: str
    destination: str
    departureDate: str
    departureTime: str
    arrivalDate: str
    arrivalTime: str
    price: float
    availableSeats: int


class TransportBooking(BaseModel):
    id: str | None = None
    holidayBookingId: str
    userId: str
    flightId: str
    numberOfPassengers: int
    seatType: str
    groundTransportId: str | None = None
    totalPrice: float | None = None
    status: str | None = None


class GroundTransport(BaseModel):
    id: str | None = None
    vehicleType: str
    provider: str
    location: str
    destination: str
    price: float
    passengerLimit: int
    availableVehicles: int

@app.get("/transport/flights", tags=["Transport - Flights"])
async def get_transport_flights():

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.get("/transport/flights/search", tags=["Transport - Flights"])
async def search_transport_flights(
    departure: str,
    destination: str,
    departureDate: str
):

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights/search",
            params={
                "departure": departure,
                "destination": destination,
                "departureDate": departureDate
            }
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.get("/transport/flights/{id}", tags=["Transport - Flights"])
async def get_transport_flight(id: str):

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.post("/transport/flights", tags=["Transport - Flights"])
async def create_transport_flight(flight: Flight):

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights",
            json=flight.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get("/transport/flights/round-trip", tags=["Transport - Flights"]) 
async def search_round_trip_flights(
    departure: str,
    destination: str,
    departureDate: str,
    returnDate: str
):
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights/round-trip",
            params={
                "departure": departure,
                "destination": destination,
                "departureDate": departureDate,
                "returnDate": returnDate
            }
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.put("/transport/flights/{id}", tags=["Transport - Flights"])
async def update_transport_flight(
    id: str,
    flight: Flight
):

    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights/{id}",
            json=flight.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Flight updated successfully"}

    return response.json()


@app.get("/transport/departure-cities", tags=["Transport - Flights"]) 
async def get_departure_cities():
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/departure-cities"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()


@app.get("/transport/destination-cities", tags=["Transport - Flights"]) 
async def get_destination_cities():
    async with httpx.AsyncClient(verify=False) as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/destination-cities"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.delete("/transport/flights/{id}", tags=["Transport - Flights"])
async def delete_transport_flight(id: str):

    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{TRANSPORT_SERVICE_URL}/api/transport/flights/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Flight deleted successfully"}

    return response.json()

# TRANSPORT BOOKINGS ENDPOINTS

@app.post("/transport/bookings", tags=["Transport - Bookings"])
async def create_transport_booking(
    booking: TransportBooking
):

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{TRANSPORT_SERVICE_URL}/api/transport/bookings",
            json=booking.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get("/transport/bookings", tags=["Transport - Bookings"])
async def get_transport_bookings():

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/bookings"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.get("/transport/bookings/{id}", tags=["Transport - Bookings"])
async def get_transport_booking(id: str):

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/bookings/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.put("/transport/bookings/{id}", tags=["Transport - Bookings"])
async def update_transport_booking(
    id: str,
    booking: TransportBooking
):

    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{TRANSPORT_SERVICE_URL}/api/transport/bookings/{id}",
            json=booking.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Transport booking updated successfully"}

    return response.json()

@app.delete("/transport/bookings/{id}", tags=["Transport - Bookings"])
async def delete_transport_booking(id: str):

    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{TRANSPORT_SERVICE_URL}/api/transport/bookings/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Transport booking deleted successfully"}

    return response.json()

# GROUND TRANSPORT ENDPOINTS

@app.get("/transport/ground", tags=["Transport - Ground Transport"])
async def get_ground_transport():

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/ground"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.post("/transport/ground", tags=["Transport - Ground Transport"])
async def create_ground_transport(
    ground_transport: GroundTransport
):

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{TRANSPORT_SERVICE_URL}/api/transport/ground",
            json=ground_transport.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 201]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get(
    "/transport/ground/search",
    tags=["Transport - Ground Transport"]
)
async def search_ground_transport(
    location: str,
    destination: str
):

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/ground/search",
            params={
                "location": location,
                "destination": destination
            }
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return []

    return response.json()

@app.get(
    "/transport/ground/{id}",
    tags=["Transport - Ground Transport"]
)
async def get_ground_transport_by_id(id: str):

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{TRANSPORT_SERVICE_URL}/api/transport/ground/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.put(
    "/transport/ground/{id}",
    tags=["Transport - Ground Transport"]
)
async def update_ground_transport(
    id: str,
    ground_transport: GroundTransport
):

    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{TRANSPORT_SERVICE_URL}/api/transport/ground/{id}",
            json=ground_transport.model_dump(
                mode="json",
                exclude_none=True
            )
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Ground transport updated successfully"}

    return response.json()

@app.delete(
    "/transport/ground/{id}",
    tags=["Transport - Ground Transport"]
)
async def delete_ground_transport(id: str):

    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{TRANSPORT_SERVICE_URL}/api/transport/ground/{id}"
        )

    if response.status_code not in [200, 204]:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    if response.status_code == 204:
        return {"message": "Ground transport deleted successfully"}

    return response.json()

# COMMUNICATION  ENDPOINTS

@app.post("/communication/email", tags=["Communication"])
async def send_email(request: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/email",
            json=request
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.post("/communication/booking-confirmation", tags=["Communication"])
async def send_booking_confirmation(request: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/booking-confirmation",
            json=request
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.post("/communication/notification", tags=["Communication"])
async def send_notification(request: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/notification",
            json=request
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.post("/communication/booking-update", tags=["Communication"])
async def send_booking_update(request: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/booking-update",
            json=request
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.post("/communication/booking-cancellation", tags=["Communication"])
async def send_booking_cancellation(request: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/booking-cancellation",
            json=request
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get("/communication/messages", tags=["Communication"])
async def get_all_communications():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/messages"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get("/communication/messages/{id}", tags=["Communication"])
async def get_communication_by_id(id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/messages/{id}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()

@app.get("/communication/customer/{customerId}", tags=["Communication"])
async def get_communications_by_customer(customerId: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{COMMUNICATION_SERVICE_URL}/api/communication/customer/{customerId}"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=response.text
        )

    return response.json()
from fastapi import FastAPI, HTTPException
import httpx
from pydantic import BaseModel
from datetime import datetime


app = FastAPI(
    title="Holiday Booking API Gateway",
    description="API Gateway for the Holiday Booking System",
    version="1.0.0"
)

PAYMENT_SERVICE_URL = "https://localhost:7070"
ORDER_SERVICE_URL = "https://localhost:7140"
USER_SERVICE_URL = "http://localhost:8081"


@app.get("/")
def root():
    return {
        "message": "Holiday Booking API Gateway is running"
    }

# ORDER MICROSERVICE ENDPOINTS 

class HolidayOrder(BaseModel):
    customerId: str
    destination: str
    hotel: str
    flight: str
    transport: str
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
            detail="Failed to create order"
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
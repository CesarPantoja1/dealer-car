from datetime import datetime, date, time
from typing import Any, List, Optional, Union, Set
from enum import Enum
from pydantic import BaseModel, field_validator


############################################
# Enumerations are defined here
############################################

############################################
# Classes are defined here
############################################
class DealershipCreate(BaseModel):
    location: str
    name: str
    contactNumber: str
    sells: Optional[List[int]] = None  # 1:N Relationship


class SaleCreate(BaseModel):
    paymentMethod: str
    saleDate: date
    salePrice: float
    involves: int  # 1:1 Relationship (mandatory)
    customer: int  # N:1 Relationship (mandatory)
    salesperson: int  # N:1 Relationship (mandatory)


class SalespersonCreate(BaseModel):
    name: str
    employeeId: str
    email: str
    handles: Optional[List[int]] = None  # 1:N Relationship


class CustomerCreate(BaseModel):
    name: str
    email: str
    phoneNumber: str
    makes: Optional[List[int]] = None  # 1:N Relationship


class CarCreate(BaseModel):
    model: str
    make: str
    vin: str
    price: float
    year: int
    sale: int  # 1:1 Relationship (mandatory)
    dealership: int  # N:1 Relationship (mandatory)



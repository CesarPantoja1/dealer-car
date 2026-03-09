import enum
from typing import List, Optional
from sqlalchemy import (
    create_engine, Column, ForeignKey, Table, Text, Boolean, String, Date, 
    Time, DateTime, Float, Integer, Enum
)
from sqlalchemy.orm import (
    column_property, DeclarativeBase, Mapped, mapped_column, relationship
)
from datetime import datetime as dt_datetime, time as dt_time, date as dt_date

class Base(DeclarativeBase):
    pass



# Tables definition for many-to-many relationships

# Tables definition
class Dealership(Base):
    __tablename__ = "dealership"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    location: Mapped[str] = mapped_column(String(100))
    contactNumber: Mapped[str] = mapped_column(String(100))

class Sale(Base):
    __tablename__ = "sale"
    id: Mapped[int] = mapped_column(primary_key=True)
    paymentMethod: Mapped[str] = mapped_column(String(100))
    saleDate: Mapped[dt_date] = mapped_column(Date)
    salePrice: Mapped[float] = mapped_column(Float)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customer.id"))
    salesperson_id: Mapped[int] = mapped_column(ForeignKey("salesperson.id"))

class Salesperson(Base):
    __tablename__ = "salesperson"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    employeeId: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100))

class Customer(Base):
    __tablename__ = "customer"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100))
    phoneNumber: Mapped[str] = mapped_column(String(100))

class Car(Base):
    __tablename__ = "car"
    id: Mapped[int] = mapped_column(primary_key=True)
    make: Mapped[str] = mapped_column(String(100))
    model: Mapped[str] = mapped_column(String(100))
    year: Mapped[int] = mapped_column(Integer)
    price: Mapped[float] = mapped_column(Float)
    vin: Mapped[str] = mapped_column(String(100))
    sale_id: Mapped[int] = mapped_column(ForeignKey("sale.id"), unique=True)
    dealership_id: Mapped[int] = mapped_column(ForeignKey("dealership.id"))


#--- Relationships of the dealership table
Dealership.sells: Mapped[List["Car"]] = relationship("Car", back_populates="dealership", foreign_keys=[Car.dealership_id])

#--- Relationships of the sale table
Sale.involves: Mapped["Car"] = relationship("Car", back_populates="sale", foreign_keys=[Car.sale_id])
Sale.customer: Mapped["Customer"] = relationship("Customer", back_populates="makes", foreign_keys=[Sale.customer_id])
Sale.salesperson: Mapped["Salesperson"] = relationship("Salesperson", back_populates="handles", foreign_keys=[Sale.salesperson_id])

#--- Relationships of the salesperson table
Salesperson.handles: Mapped[List["Sale"]] = relationship("Sale", back_populates="salesperson", foreign_keys=[Sale.salesperson_id])

#--- Relationships of the customer table
Customer.makes: Mapped[List["Sale"]] = relationship("Sale", back_populates="customer", foreign_keys=[Sale.customer_id])

#--- Relationships of the car table
Car.sale: Mapped["Sale"] = relationship("Sale", back_populates="involves", foreign_keys=[Car.sale_id])
Car.dealership: Mapped["Dealership"] = relationship("Dealership", back_populates="sells", foreign_keys=[Car.dealership_id])

# Database connection
DATABASE_URL = "sqlite:///Class_Diagram.db"  # SQLite connection
engine = create_engine(DATABASE_URL, echo=True)

# Create tables in the database
Base.metadata.create_all(engine, checkfirst=True)
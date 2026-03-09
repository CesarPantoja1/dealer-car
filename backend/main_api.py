import uvicorn
import os, json
import time as time_module
import logging
from fastapi import Depends, FastAPI, HTTPException, Request, status, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from pydantic_classes import *
from sql_alchemy import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

############################################
#
#   Initialize the database
#
############################################

def init_db():
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/Class_Diagram.db")
    # Ensure local SQLite directory exists (safe no-op for other DBs)
    os.makedirs("data", exist_ok=True)
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=False
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return SessionLocal

app = FastAPI(
    title="Class_Diagram API",
    description="Auto-generated REST API with full CRUD operations, relationship management, and advanced features",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "System", "description": "System health and statistics"},
        {"name": "Dealership", "description": "Operations for Dealership entities"},
        {"name": "Dealership Relationships", "description": "Manage Dealership relationships"},
        {"name": "Sale", "description": "Operations for Sale entities"},
        {"name": "Sale Relationships", "description": "Manage Sale relationships"},
        {"name": "Sale Methods", "description": "Execute Sale methods"},
        {"name": "Salesperson", "description": "Operations for Salesperson entities"},
        {"name": "Salesperson Relationships", "description": "Manage Salesperson relationships"},
        {"name": "Customer", "description": "Operations for Customer entities"},
        {"name": "Customer Relationships", "description": "Manage Customer relationships"},
        {"name": "Car", "description": "Operations for Car entities"},
        {"name": "Car Relationships", "description": "Manage Car relationships"},
        {"name": "Car Methods", "description": "Execute Car methods"},
    ]
)

# Enable CORS for all origins (for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or restrict to ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

############################################
#
#   Middleware
#
############################################

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests and responses."""
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response

# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time header to all responses."""
    start_time = time_module.time()
    response = await call_next(request)
    process_time = time_module.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

############################################
#
#   Exception Handlers
#
############################################

# Global exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError exceptions."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Bad Request",
            "message": str(exc),
            "detail": "Invalid input data provided"
        }
    )


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    """Handle database integrity errors."""
    logger.error(f"Database integrity error: {exc}")

    # Extract more detailed error information
    error_detail = str(exc.orig) if hasattr(exc, 'orig') else str(exc)

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "Conflict",
            "message": "Data conflict occurred",
            "detail": error_detail
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """Handle general SQLAlchemy errors."""
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "Database operation failed",
            "detail": "An internal database error occurred"
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail if isinstance(exc.detail, str) else "HTTP Error",
            "message": exc.detail,
            "detail": f"HTTP {exc.status_code} error occurred"
        }
    )

# Initialize database session
SessionLocal = init_db()
# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        logger.error("Database session rollback due to exception")
        raise
    finally:
        db.close()

############################################
#
#   Global API endpoints
#
############################################

@app.get("/", tags=["System"])
def root():
    """Root endpoint - API information"""
    return {
        "name": "Class_Diagram API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint for monitoring"""
    from datetime import datetime
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected"
    }


@app.get("/statistics", tags=["System"])
def get_statistics(database: Session = Depends(get_db)):
    """Get database statistics for all entities"""
    stats = {}
    stats["dealership_count"] = database.query(Dealership).count()
    stats["sale_count"] = database.query(Sale).count()
    stats["salesperson_count"] = database.query(Salesperson).count()
    stats["customer_count"] = database.query(Customer).count()
    stats["car_count"] = database.query(Car).count()
    stats["total_entities"] = sum(stats.values())
    return stats


############################################
#
#   BESSER Action Language standard lib
#
############################################


async def BAL_size(sequence:list) -> int:
    return len(sequence)

async def BAL_is_empty(sequence:list) -> bool:
    return len(sequence) == 0

async def BAL_add(sequence:list, elem) -> None:
    sequence.append(elem)

async def BAL_remove(sequence:list, elem) -> None:
    sequence.remove(elem)

async def BAL_contains(sequence:list, elem) -> bool:
    return elem in sequence

async def BAL_filter(sequence:list, predicate) -> list:
    return [elem for elem in sequence if predicate(elem)]

async def BAL_forall(sequence:list, predicate) -> bool:
    for elem in sequence:
        if not predicate(elem):
            return False
    return True

async def BAL_exists(sequence:list, predicate) -> bool:
    for elem in sequence:
        if predicate(elem):
            return True
    return False

async def BAL_one(sequence:list, predicate) -> bool:
    found = False
    for elem in sequence:
        if predicate(elem):
            if found:
                return False
            found = True
    return found

async def BAL_is_unique(sequence:list, mapping) -> bool:
    mapped = [mapping(elem) for elem in sequence]
    return len(set(mapped)) == len(mapped)

async def BAL_map(sequence:list, mapping) -> list:
    return [mapping(elem) for elem in sequence]

async def BAL_reduce(sequence:list, reduce_fn, aggregator) -> any:
    for elem in sequence:
        aggregator = reduce_fn(aggregator, elem)
    return aggregator


############################################
#
#   Dealership functions
#
############################################

@app.get("/dealership/", response_model=None, tags=["Dealership"])
def get_all_dealership(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Dealership)
        dealership_list = query.all()

        # Serialize with relationships included
        result = []
        for dealership_item in dealership_list:
            item_dict = dealership_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            car_list = database.query(Car).filter(Car.dealership_id == dealership_item.id).all()
            item_dict['sells'] = []
            for car_obj in car_list:
                car_dict = car_obj.__dict__.copy()
                car_dict.pop('_sa_instance_state', None)
                item_dict['sells'].append(car_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Dealership).all()


@app.get("/dealership/count/", response_model=None, tags=["Dealership"])
def get_count_dealership(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Dealership entities"""
    count = database.query(Dealership).count()
    return {"count": count}


@app.get("/dealership/paginated/", response_model=None, tags=["Dealership"])
def get_paginated_dealership(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Dealership entities"""
    total = database.query(Dealership).count()
    dealership_list = database.query(Dealership).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": dealership_list
        }

    result = []
    for dealership_item in dealership_list:
        sells_ids = database.query(Car.id).filter(Car.dealership_id == dealership_item.id).all()
        item_data = {
            "dealership": dealership_item,
            "sells_ids": [x[0] for x in sells_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/dealership/search/", response_model=None, tags=["Dealership"])
def search_dealership(
    database: Session = Depends(get_db)
) -> list:
    """Search Dealership entities by attributes"""
    query = database.query(Dealership)


    results = query.all()
    return results


@app.get("/dealership/{dealership_id}/", response_model=None, tags=["Dealership"])
async def get_dealership(dealership_id: int, database: Session = Depends(get_db)) -> Dealership:
    db_dealership = database.query(Dealership).filter(Dealership.id == dealership_id).first()
    if db_dealership is None:
        raise HTTPException(status_code=404, detail="Dealership not found")

    sells_ids = database.query(Car.id).filter(Car.dealership_id == db_dealership.id).all()
    response_data = {
        "dealership": db_dealership,
        "sells_ids": [x[0] for x in sells_ids]}
    return response_data



@app.post("/dealership/", response_model=None, tags=["Dealership"])
async def create_dealership(dealership_data: DealershipCreate, database: Session = Depends(get_db)) -> Dealership:


    db_dealership = Dealership(
        location=dealership_data.location,        name=dealership_data.name,        contactNumber=dealership_data.contactNumber        )

    database.add(db_dealership)
    database.commit()
    database.refresh(db_dealership)

    if dealership_data.sells:
        # Validate that all Car IDs exist
        for car_id in dealership_data.sells:
            db_car = database.query(Car).filter(Car.id == car_id).first()
            if not db_car:
                raise HTTPException(status_code=400, detail=f"Car with id {car_id} not found")

        # Update the related entities with the new foreign key
        database.query(Car).filter(Car.id.in_(dealership_data.sells)).update(
            {Car.dealership_id: db_dealership.id}, synchronize_session=False
        )
        database.commit()



    sells_ids = database.query(Car.id).filter(Car.dealership_id == db_dealership.id).all()
    response_data = {
        "dealership": db_dealership,
        "sells_ids": [x[0] for x in sells_ids]    }
    return response_data


@app.post("/dealership/bulk/", response_model=None, tags=["Dealership"])
async def bulk_create_dealership(items: list[DealershipCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Dealership entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_dealership = Dealership(
                location=item_data.location,                name=item_data.name,                contactNumber=item_data.contactNumber            )
            database.add(db_dealership)
            database.flush()  # Get ID without committing
            created_items.append(db_dealership.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Dealership entities"
    }


@app.delete("/dealership/bulk/", response_model=None, tags=["Dealership"])
async def bulk_delete_dealership(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Dealership entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_dealership = database.query(Dealership).filter(Dealership.id == item_id).first()
        if db_dealership:
            database.delete(db_dealership)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Dealership entities"
    }

@app.put("/dealership/{dealership_id}/", response_model=None, tags=["Dealership"])
async def update_dealership(dealership_id: int, dealership_data: DealershipCreate, database: Session = Depends(get_db)) -> Dealership:
    db_dealership = database.query(Dealership).filter(Dealership.id == dealership_id).first()
    if db_dealership is None:
        raise HTTPException(status_code=404, detail="Dealership not found")

    setattr(db_dealership, 'location', dealership_data.location)
    setattr(db_dealership, 'name', dealership_data.name)
    setattr(db_dealership, 'contactNumber', dealership_data.contactNumber)
    if dealership_data.sells is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Car).filter(Car.dealership_id == db_dealership.id).update(
            {Car.dealership_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if dealership_data.sells:
            # Validate that all IDs exist
            for car_id in dealership_data.sells:
                db_car = database.query(Car).filter(Car.id == car_id).first()
                if not db_car:
                    raise HTTPException(status_code=400, detail=f"Car with id {car_id} not found")

            # Update the related entities with the new foreign key
            database.query(Car).filter(Car.id.in_(dealership_data.sells)).update(
                {Car.dealership_id: db_dealership.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_dealership)

    sells_ids = database.query(Car.id).filter(Car.dealership_id == db_dealership.id).all()
    response_data = {
        "dealership": db_dealership,
        "sells_ids": [x[0] for x in sells_ids]    }
    return response_data


@app.delete("/dealership/{dealership_id}/", response_model=None, tags=["Dealership"])
async def delete_dealership(dealership_id: int, database: Session = Depends(get_db)):
    db_dealership = database.query(Dealership).filter(Dealership.id == dealership_id).first()
    if db_dealership is None:
        raise HTTPException(status_code=404, detail="Dealership not found")
    database.delete(db_dealership)
    database.commit()
    return db_dealership





############################################
#
#   Sale functions
#
############################################

@app.get("/sale/", response_model=None, tags=["Sale"])
def get_all_sale(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Sale)
        query = query.options(joinedload(Sale.involves))
        query = query.options(joinedload(Sale.customer))
        query = query.options(joinedload(Sale.salesperson))
        sale_list = query.all()

        # Serialize with relationships included
        result = []
        for sale_item in sale_list:
            item_dict = sale_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if sale_item.involves:
                related_obj = sale_item.involves
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['involves'] = related_dict
            else:
                item_dict['involves'] = None
            if sale_item.customer:
                related_obj = sale_item.customer
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['customer'] = related_dict
            else:
                item_dict['customer'] = None
            if sale_item.salesperson:
                related_obj = sale_item.salesperson
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['salesperson'] = related_dict
            else:
                item_dict['salesperson'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Sale).all()


@app.get("/sale/count/", response_model=None, tags=["Sale"])
def get_count_sale(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Sale entities"""
    count = database.query(Sale).count()
    return {"count": count}


@app.get("/sale/paginated/", response_model=None, tags=["Sale"])
def get_paginated_sale(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Sale entities"""
    total = database.query(Sale).count()
    sale_list = database.query(Sale).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": sale_list
    }


@app.get("/sale/search/", response_model=None, tags=["Sale"])
def search_sale(
    database: Session = Depends(get_db)
) -> list:
    """Search Sale entities by attributes"""
    query = database.query(Sale)


    results = query.all()
    return results


@app.get("/sale/{sale_id}/", response_model=None, tags=["Sale"])
async def get_sale(sale_id: int, database: Session = Depends(get_db)) -> Sale:
    db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
    if db_sale is None:
        raise HTTPException(status_code=404, detail="Sale not found")

    response_data = {
        "sale": db_sale,
}
    return response_data



@app.post("/sale/", response_model=None, tags=["Sale"])
async def create_sale(sale_data: SaleCreate, database: Session = Depends(get_db)) -> Sale:

    if sale_data.customer is not None:
        db_customer = database.query(Customer).filter(Customer.id == sale_data.customer).first()
        if not db_customer:
            raise HTTPException(status_code=400, detail="Customer not found")
    else:
        raise HTTPException(status_code=400, detail="Customer ID is required")
    if sale_data.salesperson is not None:
        db_salesperson = database.query(Salesperson).filter(Salesperson.id == sale_data.salesperson).first()
        if not db_salesperson:
            raise HTTPException(status_code=400, detail="Salesperson not found")
    else:
        raise HTTPException(status_code=400, detail="Salesperson ID is required")

    db_sale = Sale(
        paymentMethod=sale_data.paymentMethod,        saleDate=sale_data.saleDate,        salePrice=sale_data.salePrice,        customer_id=sale_data.customer,        salesperson_id=sale_data.salesperson        )

    database.add(db_sale)
    database.commit()
    database.refresh(db_sale)




    return db_sale


@app.post("/sale/bulk/", response_model=None, tags=["Sale"])
async def bulk_create_sale(items: list[SaleCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Sale entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.customer:
                raise ValueError("Customer ID is required")
            if not item_data.salesperson:
                raise ValueError("Salesperson ID is required")

            db_sale = Sale(
                paymentMethod=item_data.paymentMethod,                saleDate=item_data.saleDate,                salePrice=item_data.salePrice,                customer_id=item_data.customer,                salesperson_id=item_data.salesperson            )
            database.add(db_sale)
            database.flush()  # Get ID without committing
            created_items.append(db_sale.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Sale entities"
    }


@app.delete("/sale/bulk/", response_model=None, tags=["Sale"])
async def bulk_delete_sale(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Sale entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_sale = database.query(Sale).filter(Sale.id == item_id).first()
        if db_sale:
            database.delete(db_sale)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Sale entities"
    }

@app.put("/sale/{sale_id}/", response_model=None, tags=["Sale"])
async def update_sale(sale_id: int, sale_data: SaleCreate, database: Session = Depends(get_db)) -> Sale:
    db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
    if db_sale is None:
        raise HTTPException(status_code=404, detail="Sale not found")

    setattr(db_sale, 'paymentMethod', sale_data.paymentMethod)
    setattr(db_sale, 'saleDate', sale_data.saleDate)
    setattr(db_sale, 'salePrice', sale_data.salePrice)
    if sale_data.customer is not None:
        db_customer = database.query(Customer).filter(Customer.id == sale_data.customer).first()
        if not db_customer:
            raise HTTPException(status_code=400, detail="Customer not found")
        setattr(db_sale, 'customer_id', sale_data.customer)
    if sale_data.salesperson is not None:
        db_salesperson = database.query(Salesperson).filter(Salesperson.id == sale_data.salesperson).first()
        if not db_salesperson:
            raise HTTPException(status_code=400, detail="Salesperson not found")
        setattr(db_sale, 'salesperson_id', sale_data.salesperson)
    database.commit()
    database.refresh(db_sale)

    return db_sale


@app.delete("/sale/{sale_id}/", response_model=None, tags=["Sale"])
async def delete_sale(sale_id: int, database: Session = Depends(get_db)):
    db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
    if db_sale is None:
        raise HTTPException(status_code=404, detail="Sale not found")
    database.delete(db_sale)
    database.commit()
    return db_sale



############################################
#   Sale Method Endpoints
############################################




@app.post("/sale/methods/processSale/", response_model=None, tags=["Sale Methods"])
async def sale_processSale(
    database: Session = Depends(get_db)
):
    """
    Execute the processSale class method on Sale.
    This method operates on all Sale entities or performs class-level operations.
    """
    try:
        # Capture stdout to include print outputs in the response
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output


        # Method body not defined
        result = None

        # Restore stdout
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        # Handle result serialization
        if hasattr(result, '__iter__') and not isinstance(result, (str, dict)):
            # It's a list of entities
            result_data = []
            for item in result:
                if hasattr(item, '__dict__'):
                    item_dict = {k: v for k, v in item.__dict__.items() if not k.startswith('_')}
                    result_data.append(item_dict)
                else:
                    result_data.append(str(item))
            result = result_data
        elif hasattr(result, '__dict__'):
            result = {k: v for k, v in result.__dict__.items() if not k.startswith('_')}

        return {
            "class": "Sale",
            "method": "processSale",
            "status": "executed",
            "result": result,
            "output": output if output else None
        }
    except Exception as e:
        sys.stdout = sys.__stdout__
        raise HTTPException(status_code=500, detail=f"Method execution failed: {str(e)}")




############################################
#
#   Salesperson functions
#
############################################

@app.get("/salesperson/", response_model=None, tags=["Salesperson"])
def get_all_salesperson(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Salesperson)
        salesperson_list = query.all()

        # Serialize with relationships included
        result = []
        for salesperson_item in salesperson_list:
            item_dict = salesperson_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            sale_list = database.query(Sale).filter(Sale.salesperson_id == salesperson_item.id).all()
            item_dict['handles'] = []
            for sale_obj in sale_list:
                sale_dict = sale_obj.__dict__.copy()
                sale_dict.pop('_sa_instance_state', None)
                item_dict['handles'].append(sale_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Salesperson).all()


@app.get("/salesperson/count/", response_model=None, tags=["Salesperson"])
def get_count_salesperson(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Salesperson entities"""
    count = database.query(Salesperson).count()
    return {"count": count}


@app.get("/salesperson/paginated/", response_model=None, tags=["Salesperson"])
def get_paginated_salesperson(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Salesperson entities"""
    total = database.query(Salesperson).count()
    salesperson_list = database.query(Salesperson).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": salesperson_list
        }

    result = []
    for salesperson_item in salesperson_list:
        handles_ids = database.query(Sale.id).filter(Sale.salesperson_id == salesperson_item.id).all()
        item_data = {
            "salesperson": salesperson_item,
            "handles_ids": [x[0] for x in handles_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/salesperson/search/", response_model=None, tags=["Salesperson"])
def search_salesperson(
    database: Session = Depends(get_db)
) -> list:
    """Search Salesperson entities by attributes"""
    query = database.query(Salesperson)


    results = query.all()
    return results


@app.get("/salesperson/{salesperson_id}/", response_model=None, tags=["Salesperson"])
async def get_salesperson(salesperson_id: int, database: Session = Depends(get_db)) -> Salesperson:
    db_salesperson = database.query(Salesperson).filter(Salesperson.id == salesperson_id).first()
    if db_salesperson is None:
        raise HTTPException(status_code=404, detail="Salesperson not found")

    handles_ids = database.query(Sale.id).filter(Sale.salesperson_id == db_salesperson.id).all()
    response_data = {
        "salesperson": db_salesperson,
        "handles_ids": [x[0] for x in handles_ids]}
    return response_data



@app.post("/salesperson/", response_model=None, tags=["Salesperson"])
async def create_salesperson(salesperson_data: SalespersonCreate, database: Session = Depends(get_db)) -> Salesperson:


    db_salesperson = Salesperson(
        name=salesperson_data.name,        employeeId=salesperson_data.employeeId,        email=salesperson_data.email        )

    database.add(db_salesperson)
    database.commit()
    database.refresh(db_salesperson)

    if salesperson_data.handles:
        # Validate that all Sale IDs exist
        for sale_id in salesperson_data.handles:
            db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
            if not db_sale:
                raise HTTPException(status_code=400, detail=f"Sale with id {sale_id} not found")

        # Update the related entities with the new foreign key
        database.query(Sale).filter(Sale.id.in_(salesperson_data.handles)).update(
            {Sale.salesperson_id: db_salesperson.id}, synchronize_session=False
        )
        database.commit()



    handles_ids = database.query(Sale.id).filter(Sale.salesperson_id == db_salesperson.id).all()
    response_data = {
        "salesperson": db_salesperson,
        "handles_ids": [x[0] for x in handles_ids]    }
    return response_data


@app.post("/salesperson/bulk/", response_model=None, tags=["Salesperson"])
async def bulk_create_salesperson(items: list[SalespersonCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Salesperson entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_salesperson = Salesperson(
                name=item_data.name,                employeeId=item_data.employeeId,                email=item_data.email            )
            database.add(db_salesperson)
            database.flush()  # Get ID without committing
            created_items.append(db_salesperson.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Salesperson entities"
    }


@app.delete("/salesperson/bulk/", response_model=None, tags=["Salesperson"])
async def bulk_delete_salesperson(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Salesperson entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_salesperson = database.query(Salesperson).filter(Salesperson.id == item_id).first()
        if db_salesperson:
            database.delete(db_salesperson)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Salesperson entities"
    }

@app.put("/salesperson/{salesperson_id}/", response_model=None, tags=["Salesperson"])
async def update_salesperson(salesperson_id: int, salesperson_data: SalespersonCreate, database: Session = Depends(get_db)) -> Salesperson:
    db_salesperson = database.query(Salesperson).filter(Salesperson.id == salesperson_id).first()
    if db_salesperson is None:
        raise HTTPException(status_code=404, detail="Salesperson not found")

    setattr(db_salesperson, 'name', salesperson_data.name)
    setattr(db_salesperson, 'employeeId', salesperson_data.employeeId)
    setattr(db_salesperson, 'email', salesperson_data.email)
    if salesperson_data.handles is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Sale).filter(Sale.salesperson_id == db_salesperson.id).update(
            {Sale.salesperson_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if salesperson_data.handles:
            # Validate that all IDs exist
            for sale_id in salesperson_data.handles:
                db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
                if not db_sale:
                    raise HTTPException(status_code=400, detail=f"Sale with id {sale_id} not found")

            # Update the related entities with the new foreign key
            database.query(Sale).filter(Sale.id.in_(salesperson_data.handles)).update(
                {Sale.salesperson_id: db_salesperson.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_salesperson)

    handles_ids = database.query(Sale.id).filter(Sale.salesperson_id == db_salesperson.id).all()
    response_data = {
        "salesperson": db_salesperson,
        "handles_ids": [x[0] for x in handles_ids]    }
    return response_data


@app.delete("/salesperson/{salesperson_id}/", response_model=None, tags=["Salesperson"])
async def delete_salesperson(salesperson_id: int, database: Session = Depends(get_db)):
    db_salesperson = database.query(Salesperson).filter(Salesperson.id == salesperson_id).first()
    if db_salesperson is None:
        raise HTTPException(status_code=404, detail="Salesperson not found")
    database.delete(db_salesperson)
    database.commit()
    return db_salesperson





############################################
#
#   Customer functions
#
############################################

@app.get("/customer/", response_model=None, tags=["Customer"])
def get_all_customer(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Customer)
        customer_list = query.all()

        # Serialize with relationships included
        result = []
        for customer_item in customer_list:
            item_dict = customer_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            sale_list = database.query(Sale).filter(Sale.customer_id == customer_item.id).all()
            item_dict['makes'] = []
            for sale_obj in sale_list:
                sale_dict = sale_obj.__dict__.copy()
                sale_dict.pop('_sa_instance_state', None)
                item_dict['makes'].append(sale_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Customer).all()


@app.get("/customer/count/", response_model=None, tags=["Customer"])
def get_count_customer(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Customer entities"""
    count = database.query(Customer).count()
    return {"count": count}


@app.get("/customer/paginated/", response_model=None, tags=["Customer"])
def get_paginated_customer(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Customer entities"""
    total = database.query(Customer).count()
    customer_list = database.query(Customer).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": customer_list
        }

    result = []
    for customer_item in customer_list:
        makes_ids = database.query(Sale.id).filter(Sale.customer_id == customer_item.id).all()
        item_data = {
            "customer": customer_item,
            "makes_ids": [x[0] for x in makes_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }


@app.get("/customer/search/", response_model=None, tags=["Customer"])
def search_customer(
    database: Session = Depends(get_db)
) -> list:
    """Search Customer entities by attributes"""
    query = database.query(Customer)


    results = query.all()
    return results


@app.get("/customer/{customer_id}/", response_model=None, tags=["Customer"])
async def get_customer(customer_id: int, database: Session = Depends(get_db)) -> Customer:
    db_customer = database.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    makes_ids = database.query(Sale.id).filter(Sale.customer_id == db_customer.id).all()
    response_data = {
        "customer": db_customer,
        "makes_ids": [x[0] for x in makes_ids]}
    return response_data



@app.post("/customer/", response_model=None, tags=["Customer"])
async def create_customer(customer_data: CustomerCreate, database: Session = Depends(get_db)) -> Customer:


    db_customer = Customer(
        name=customer_data.name,        email=customer_data.email,        phoneNumber=customer_data.phoneNumber        )

    database.add(db_customer)
    database.commit()
    database.refresh(db_customer)

    if customer_data.makes:
        # Validate that all Sale IDs exist
        for sale_id in customer_data.makes:
            db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
            if not db_sale:
                raise HTTPException(status_code=400, detail=f"Sale with id {sale_id} not found")

        # Update the related entities with the new foreign key
        database.query(Sale).filter(Sale.id.in_(customer_data.makes)).update(
            {Sale.customer_id: db_customer.id}, synchronize_session=False
        )
        database.commit()



    makes_ids = database.query(Sale.id).filter(Sale.customer_id == db_customer.id).all()
    response_data = {
        "customer": db_customer,
        "makes_ids": [x[0] for x in makes_ids]    }
    return response_data


@app.post("/customer/bulk/", response_model=None, tags=["Customer"])
async def bulk_create_customer(items: list[CustomerCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Customer entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_customer = Customer(
                name=item_data.name,                email=item_data.email,                phoneNumber=item_data.phoneNumber            )
            database.add(db_customer)
            database.flush()  # Get ID without committing
            created_items.append(db_customer.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Customer entities"
    }


@app.delete("/customer/bulk/", response_model=None, tags=["Customer"])
async def bulk_delete_customer(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Customer entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_customer = database.query(Customer).filter(Customer.id == item_id).first()
        if db_customer:
            database.delete(db_customer)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Customer entities"
    }

@app.put("/customer/{customer_id}/", response_model=None, tags=["Customer"])
async def update_customer(customer_id: int, customer_data: CustomerCreate, database: Session = Depends(get_db)) -> Customer:
    db_customer = database.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    setattr(db_customer, 'name', customer_data.name)
    setattr(db_customer, 'email', customer_data.email)
    setattr(db_customer, 'phoneNumber', customer_data.phoneNumber)
    if customer_data.makes is not None:
        # Clear all existing relationships (set foreign key to NULL)
        database.query(Sale).filter(Sale.customer_id == db_customer.id).update(
            {Sale.customer_id: None}, synchronize_session=False
        )

        # Set new relationships if list is not empty
        if customer_data.makes:
            # Validate that all IDs exist
            for sale_id in customer_data.makes:
                db_sale = database.query(Sale).filter(Sale.id == sale_id).first()
                if not db_sale:
                    raise HTTPException(status_code=400, detail=f"Sale with id {sale_id} not found")

            # Update the related entities with the new foreign key
            database.query(Sale).filter(Sale.id.in_(customer_data.makes)).update(
                {Sale.customer_id: db_customer.id}, synchronize_session=False
            )
    database.commit()
    database.refresh(db_customer)

    makes_ids = database.query(Sale.id).filter(Sale.customer_id == db_customer.id).all()
    response_data = {
        "customer": db_customer,
        "makes_ids": [x[0] for x in makes_ids]    }
    return response_data


@app.delete("/customer/{customer_id}/", response_model=None, tags=["Customer"])
async def delete_customer(customer_id: int, database: Session = Depends(get_db)):
    db_customer = database.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    database.delete(db_customer)
    database.commit()
    return db_customer





############################################
#
#   Car functions
#
############################################

@app.get("/car/", response_model=None, tags=["Car"])
def get_all_car(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    from sqlalchemy.orm import joinedload

    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Car)
        query = query.options(joinedload(Car.sale))
        query = query.options(joinedload(Car.dealership))
        car_list = query.all()

        # Serialize with relationships included
        result = []
        for car_item in car_list:
            item_dict = car_item.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if car_item.sale:
                related_obj = car_item.sale
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['sale'] = related_dict
            else:
                item_dict['sale'] = None
            if car_item.dealership:
                related_obj = car_item.dealership
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['dealership'] = related_dict
            else:
                item_dict['dealership'] = None


            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Car).all()


@app.get("/car/count/", response_model=None, tags=["Car"])
def get_count_car(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Car entities"""
    count = database.query(Car).count()
    return {"count": count}


@app.get("/car/paginated/", response_model=None, tags=["Car"])
def get_paginated_car(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Car entities"""
    total = database.query(Car).count()
    car_list = database.query(Car).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": car_list
    }


@app.get("/car/search/", response_model=None, tags=["Car"])
def search_car(
    database: Session = Depends(get_db)
) -> list:
    """Search Car entities by attributes"""
    query = database.query(Car)


    results = query.all()
    return results


@app.get("/car/{car_id}/", response_model=None, tags=["Car"])
async def get_car(car_id: int, database: Session = Depends(get_db)) -> Car:
    db_car = database.query(Car).filter(Car.id == car_id).first()
    if db_car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    response_data = {
        "car": db_car,
}
    return response_data



@app.post("/car/", response_model=None, tags=["Car"])
async def create_car(car_data: CarCreate, database: Session = Depends(get_db)) -> Car:

    if car_data.sale is not None:
        db_sale = database.query(Sale).filter(Sale.id == car_data.sale).first()
        if not db_sale:
            raise HTTPException(status_code=400, detail="Sale not found")
    else:
        raise HTTPException(status_code=400, detail="Sale ID is required")
    if car_data.dealership is not None:
        db_dealership = database.query(Dealership).filter(Dealership.id == car_data.dealership).first()
        if not db_dealership:
            raise HTTPException(status_code=400, detail="Dealership not found")
    else:
        raise HTTPException(status_code=400, detail="Dealership ID is required")

    db_car = Car(
        model=car_data.model,        make=car_data.make,        vin=car_data.vin,        price=car_data.price,        year=car_data.year,        sale_id=car_data.sale,        dealership_id=car_data.dealership        )

    database.add(db_car)
    database.commit()
    database.refresh(db_car)




    return db_car


@app.post("/car/bulk/", response_model=None, tags=["Car"])
async def bulk_create_car(items: list[CarCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Car entities at once"""
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if not item_data.sale:
                raise ValueError("Sale ID is required")
            if not item_data.dealership:
                raise ValueError("Dealership ID is required")

            db_car = Car(
                model=item_data.model,                make=item_data.make,                vin=item_data.vin,                price=item_data.price,                year=item_data.year,                sale_id=item_data.sale,                dealership_id=item_data.dealership            )
            database.add(db_car)
            database.flush()  # Get ID without committing
            created_items.append(db_car.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Car entities"
    }


@app.delete("/car/bulk/", response_model=None, tags=["Car"])
async def bulk_delete_car(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Car entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_car = database.query(Car).filter(Car.id == item_id).first()
        if db_car:
            database.delete(db_car)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Car entities"
    }

@app.put("/car/{car_id}/", response_model=None, tags=["Car"])
async def update_car(car_id: int, car_data: CarCreate, database: Session = Depends(get_db)) -> Car:
    db_car = database.query(Car).filter(Car.id == car_id).first()
    if db_car is None:
        raise HTTPException(status_code=404, detail="Car not found")

    setattr(db_car, 'model', car_data.model)
    setattr(db_car, 'make', car_data.make)
    setattr(db_car, 'vin', car_data.vin)
    setattr(db_car, 'price', car_data.price)
    setattr(db_car, 'year', car_data.year)
    if car_data.sale is not None:
        db_sale = database.query(Sale).filter(Sale.id == car_data.sale).first()
        if not db_sale:
            raise HTTPException(status_code=400, detail="Sale not found")
        setattr(db_car, 'sale_id', car_data.sale)
    if car_data.dealership is not None:
        db_dealership = database.query(Dealership).filter(Dealership.id == car_data.dealership).first()
        if not db_dealership:
            raise HTTPException(status_code=400, detail="Dealership not found")
        setattr(db_car, 'dealership_id', car_data.dealership)
    database.commit()
    database.refresh(db_car)

    return db_car


@app.delete("/car/{car_id}/", response_model=None, tags=["Car"])
async def delete_car(car_id: int, database: Session = Depends(get_db)):
    db_car = database.query(Car).filter(Car.id == car_id).first()
    if db_car is None:
        raise HTTPException(status_code=404, detail="Car not found")
    database.delete(db_car)
    database.commit()
    return db_car



############################################
#   Car Method Endpoints
############################################




@app.post("/car/methods/getDetails/", response_model=None, tags=["Car Methods"])
async def car_getDetails(
    database: Session = Depends(get_db)
):
    """
    Execute the getDetails class method on Car.
    This method operates on all Car entities or performs class-level operations.
    """
    try:
        # Capture stdout to include print outputs in the response
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output


        # Method body not defined
        result = None

        # Restore stdout
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()

        # Handle result serialization
        if hasattr(result, '__iter__') and not isinstance(result, (str, dict)):
            # It's a list of entities
            result_data = []
            for item in result:
                if hasattr(item, '__dict__'):
                    item_dict = {k: v for k, v in item.__dict__.items() if not k.startswith('_')}
                    result_data.append(item_dict)
                else:
                    result_data.append(str(item))
            result = result_data
        elif hasattr(result, '__dict__'):
            result = {k: v for k, v in result.__dict__.items() if not k.startswith('_')}

        return {
            "class": "Car",
            "method": "getDetails",
            "status": "executed",
            "result": result,
            "output": output if output else None
        }
    except Exception as e:
        sys.stdout = sys.__stdout__
        raise HTTPException(status_code=500, detail=f"Method execution failed: {str(e)}")






############################################
# Maintaining the server
############################################
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)




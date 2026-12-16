from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app import models
from app.schemas import BloodInventoryCreate, BloodInventoryResponse

router = APIRouter(
    prefix="/inventory",
    tags=["Blood Inventory"]
)

VALID_BLOOD_GROUPS = {
    "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"
}


@router.post("/", response_model=BloodInventoryResponse)
def add_inventory(
    data: BloodInventoryCreate,
    db: Session = Depends(get_db)
):
    blood_group = data.blood_group.strip().upper()

    if blood_group not in VALID_BLOOD_GROUPS:
        raise HTTPException(
            status_code=400,
            detail="Invalid blood group"
        )

    if data.units_available < 0:
        raise HTTPException(
            status_code=400,
            detail="Units cannot be negative"
        )

    blood_bank = db.query(models.BloodBank).filter(
        models.BloodBank.id == data.blood_bank_id
    ).first()

    if not blood_bank:
        raise HTTPException(
            status_code=404,
            detail="Blood bank not found"
        )

    inventory = models.BloodInventory(
        blood_bank_id=data.blood_bank_id,
        blood_group=blood_group,
        units_available=data.units_available,
        last_updated=datetime.utcnow()
    )

    try:
        db.add(inventory)
        db.commit()
        db.refresh(inventory)
        return inventory

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Unable to add inventory"
        )


@router.get("/", response_model=list[BloodInventoryResponse])
def get_inventory(db: Session = Depends(get_db)):
    return db.query(models.BloodInventory).order_by(
        models.BloodInventory.id.desc()
    ).all()


@router.get("/{inventory_id}", response_model=BloodInventoryResponse)
def get_inventory_by_id(
    inventory_id: int,
    db: Session = Depends(get_db)
):
    inventory = db.query(models.BloodInventory).filter(
        models.BloodInventory.id == inventory_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    return inventory


@router.put("/{inventory_id}", response_model=BloodInventoryResponse)
def update_inventory(
    inventory_id: int,
    data: BloodInventoryCreate,
    db: Session = Depends(get_db)
):
    inventory = db.query(models.BloodInventory).filter(
        models.BloodInventory.id == inventory_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    blood_group = data.blood_group.strip().upper()

    if blood_group not in VALID_BLOOD_GROUPS:
        raise HTTPException(
            status_code=400,
            detail="Invalid blood group"
        )

    if data.units_available < 0:
        raise HTTPException(
            status_code=400,
            detail="Units cannot be negative"
        )

    blood_bank = db.query(models.BloodBank).filter(
        models.BloodBank.id == data.blood_bank_id
    ).first()

    if not blood_bank:
        raise HTTPException(
            status_code=404,
            detail="Blood bank not found"
        )

    inventory.blood_bank_id = data.blood_bank_id
    inventory.blood_group = blood_group
    inventory.units_available = data.units_available
    inventory.last_updated = datetime.utcnow()

    db.commit()
    db.refresh(inventory)

    return inventory


@router.delete("/{inventory_id}")
def delete_inventory(
    inventory_id: int,
    db: Session = Depends(get_db)
):
    inventory = db.query(models.BloodInventory).filter(
        models.BloodInventory.id == inventory_id
    ).first()

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    db.delete(inventory)
    db.commit()

    return {
        "message": "Inventory deleted successfully"
    }
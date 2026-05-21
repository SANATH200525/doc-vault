from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import dbuser
from schemas import usercreate, userresponse
from security import hash_pass

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=userresponse)
def create_user(user: usercreate, db: Session = Depends(get_db)):
    hashed_pass = hash_pass(user.password)
    db_user = dbuser(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hash_pass=hashed_pass
    )
    
    db.add(db_user)
    try:
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback() 
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
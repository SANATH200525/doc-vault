from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext # type: ignore
from jose import jwt, JWTError # type: ignore
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

# Import our custom database tools
from database import get_db
from models import dbuser

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto") 

secret_key = "my_secret_key" 
algorithm = "HS256"
expire_time_min = 30 

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict): 
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_time_min)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=algorithm)
    return encoded_jwt

def hash_pass(password: str): 
    return pwd_context.hash(password) 

def verify_pass(text_pass: str, hashed_pass: str):
    return pwd_context.verify(text_pass, hashed_pass)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(dbuser).filter(dbuser.username == username).first()
    if user is None:
        raise credentials_exception
        
    return user
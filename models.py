import uuid
from sqlalchemy import Column, String, Boolean
from database import Base 

class dbuser(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    full_name = Column(String)
    hash_pass = Column(String)
    disabled = Column(Boolean, default=False)
    
class dbfile(Base):
    __tablename__ = "files"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    file_name = Column(String)
    file_path = Column(String)
    owner_id = Column(String)
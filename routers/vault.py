import os
import uuid
import shutil
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from models import dbfile, dbuser
from security import get_current_user

router = APIRouter(tags=["Vault"])

if not os.path.exists("uploads"):
    os.makedirs("uploads")

@router.get("/vault")
def open_vault(current_user: dbuser = Depends(get_current_user), db: Session = Depends(get_db)):
    user_files = db.query(dbfile).filter(dbfile.owner_id == current_user.id).all()
    file_list = [{"id": file.id, "filename": file.file_name} for file in user_files]
    
    return {
        "message": f"Welcome back, {current_user.username}! The vault is open.",
        "your_secret_files": file_list
    }

@router.post("/upload/")
def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: dbuser = Depends(get_current_user)):
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    path = os.path.join("uploads", unique_filename)
    
    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    new_file = dbfile(
        file_name=file.filename,
        file_path=path,
        owner_id=current_user.id
    )
    db.add(new_file)
    db.commit()
    return {"message": "file securely uploaded successfully!!", "filename": file.filename}

@router.get("/download/{file_id}")
def download_document(file_id: str, db: Session = Depends(get_db), current_user: dbuser = Depends(get_current_user)):
    requested_file = db.query(dbfile).filter(dbfile.id == file_id).first()
    if not requested_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="file not found in the vault"
        )
    if requested_file.owner_id != current_user.id: 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="you are not authorized to access this file!!"
        )
        
    return FileResponse(
        path=requested_file.file_path,
        filename=requested_file.file_name
    )

@router.delete("/delete/{file_id}")
def delete_document(file_id: str, db: Session = Depends(get_db), current_user: dbuser = Depends(get_current_user)):
    requested_file = db.query(dbfile).filter(dbfile.id == file_id).first()
    if not requested_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="file doesnt exist"
        )
        
    if current_user.id != requested_file.owner_id: 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="you are not authorized to access/delete this file."
        )
        
    try: 
        if os.path.exists(requested_file.file_path):
            os.remove(requested_file.file_path)
    except Exception as e: 
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"could not delete this file : {str(e)}"
        )
        
    db.delete(requested_file)
    db.commit()
    return {"message": f"successfully deleted file : {requested_file.file_name}"}
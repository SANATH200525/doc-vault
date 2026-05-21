from pydantic import BaseModel

class userbase(BaseModel):
    username: str
    email: str
    full_name: str | None = None 

class usercreate(userbase): 
    password: str

class userresponse(userbase):
    id: str
    disabled: bool
    
    class Config:
        from_attributes = True
from pydantic import BaseModel , Field

class PostCreate(BaseModel): 
    title : str 
    content : str 

class PostResponseDataSchema(BaseModel): 
    title : str 
    slug : str 
    content : str 

    class Config: 
        from_attributes = True

class PostResponse(BaseModel):
    status : str 
    message : str
    data : PostResponseDataSchema | list[PostResponseDataSchema]

class PostUpdateSchema(BaseModel):
    title : str 
    content : str 


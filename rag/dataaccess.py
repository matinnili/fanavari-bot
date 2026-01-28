from dto.person import Person, UserCreate, position_list, position2level, level2position
from fastapi.logger import logger
from dto.person import Person, UserCreate

from typing import Optional

from fastapi import HTTPException, Response, status, Depends
from fastapi.security import OAuth2PasswordBearer

from passlib.context import CryptContext
from jose import JWTError, jwt


import pymongo
import motor.motor_asyncio

client =  motor.motor_asyncio.AsyncIOMotorClient('mongodb://root:Ehze84mshssD7ZzVtrwuDWbtBE4gc803@7ec7b8d7-df05-4a20-bb52-1f6894c253e6.hsvc.ir:30969/interview?authSource=admin&retryWrites=true&w=majority')
db=client["interview"]

person_collection=db["person"]

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = "your-secret-key-here"  # Change this in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


def get_password_hash(password: str) -> str:
    # Synchronous function - no async needed as it's CPU-bound
    return password
    
async def find_by_username(username: str) -> Optional[dict]:
    try:
        query = {"username": username}
        # Await MongoDB operation
        person = await person_collection.find_one(query)

        if person:
            person.pop('_id', None)
            return person
        return None
    except Exception as e:
        logger.error(f"Error finding user: {str(e)}")
        return None
    
async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # Await the async database call
    user = await find_by_username(username)
    if user is None:
        raise credentials_exception
    return user

async def exist_username(username: str) -> bool:
    try:
        query = {"username": username}
        # Await MongoDB operation
        item = await person_collection.find_one(query)
        return bool(item)
    except Exception as e:
        return False
    
async def create_user(user: UserCreate) -> Optional[dict]:
    # Await the username check
    if await exist_username(user.username):
        return None

    person_instance = Person(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        first_name=user.first_name,
        last_name=user.last_name,
        company_name=user.company_name,
        position=user.position,
        department=user.department,
        courses="",
        gender="مرد",
        characteristics="",
        cv=""
    )

    user_dict = person_instance.dict(by_alias=True)
    user_dict["_id"] = str(user_dict["_id"])
    user_dict["disabled"] = False
    user_dict["access_level"] = position2level(user_dict["position"])

    # Await MongoDB operation
    await person_collection.insert_one(user_dict)
    
    return user_dict
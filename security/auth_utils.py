from jose import jwt
from passlib.context import CryptContext
from datetime import datetime ,timedelta,timezone
import os
import hashlib
from dotenv import load_dotenv

load_dotenv()

MINUTES_FOR_ACCESS_TOKEN =int (os.getenv("ACCESS_TOKEN_EXPIRY_MINUTES","15"))
MINUTES_FOR_REFRESH_TOKEN =int ( os.getenv("REFRESH_TOKEN_EXPIRY_MINUTES","60"))
SECURITY_KEY = os.getenv("SECURITY_KEY")
ALGORITHM = os.getenv("ALGORITHM")

pwt_context = CryptContext(schemes=["bcrypt"],deprecated ="auto")

def createAccessToken(subject : str):
    expire = datetime.now(timezone.utc) +  timedelta(minutes=MINUTES_FOR_ACCESS_TOKEN)
    payload = {"exp": expire, "sub": str(subject) , "type" : "access"}
    encoded_jwt  = jwt.encode(payload,SECURITY_KEY,algorithm=ALGORITHM)
    return encoded_jwt

def createRefreshToken(subject : str):
    expire = datetime.now(timezone.utc)  +  timedelta(minutes=MINUTES_FOR_REFRESH_TOKEN)
    payload = {"exp": expire, "sub": str(subject) ,"type" : "refresh"}
    encoded_jwt  = jwt.encode(payload,SECURITY_KEY,algorithm=ALGORITHM)
    return encoded_jwt


def verifyPassword(original_pass ,crypted_pass):
    sha256_hash = hashlib.sha256(original_pass.encode('utf-8')).hexdigest()
    return pwt_context.verify(sha256_hash,crypted_pass) 

def getHashPassword(password : str):
    sha256_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
    return pwt_context.hash(sha256_hash)
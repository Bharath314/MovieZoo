import uuid

from pydantic import BaseModel


# Contents of JWT token
class TokenPayload(BaseModel):
    sub: uuid.UUID


class Message(BaseModel):
    message: str

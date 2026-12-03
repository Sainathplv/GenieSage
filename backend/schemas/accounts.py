from pydantic import BaseModel, Field


class Credentials(BaseModel):
    name: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=12, max_length=128)


class GoogleCredential(BaseModel):
    credential: str = Field(min_length=1, max_length=8192)


class RecoveryReset(Credentials):
    code: str = Field(min_length=20, max_length=128)


class PasswordConfirmation(BaseModel):
    password: str = Field(min_length=12, max_length=128)

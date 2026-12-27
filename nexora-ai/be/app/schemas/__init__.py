import uuid
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class In(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID

class Login(In):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class Register(Login):
    name: str = Field(min_length=1, max_length=80)

class Refresh(In):
    refresh_token: str

class Tokens(BaseModel):
    access_token: str
    refresh_token: str

class UserOut(Out):
    email: str
    name: str

class Name(In):
    name: str = Field(min_length=1, max_length=80)

class WorkspaceOut(Out):
    name: str
    kind: str

class AgentIn(In):
    name: str = Field(min_length=1, max_length=80)
    description: str = Field("", max_length=1000)
    agent_type: str = Field(min_length=1, max_length=40)
    system_prompt: str = Field(min_length=1, max_length=8000)
    model_provider: str = Field(min_length=1, max_length=40)
    model_name: str = Field(min_length=1, max_length=100)
    temperature: float = Field(0.7, ge=0, le=1)
    status: Literal["active", "inactive"] = "inactive"
    configuration: dict = {}

class AgentOut(AgentIn, Out):
    model_config = ConfigDict(from_attributes=True, extra="ignore")
    workspace_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

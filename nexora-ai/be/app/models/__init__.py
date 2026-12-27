import uuid
from datetime import datetime
from sqlalchemy import ForeignKey, JSON, String, Text, func, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column as col

class Base(DeclarativeBase):
    pass

class Row:
    id: Mapped[uuid.UUID] = col(primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = col(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = col(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

def fk(target, **kw):
    return col(ForeignKey(target, ondelete="CASCADE"), index=True, **kw)

class User(Row, Base):
    __tablename__ = "users"
    email: Mapped[str] = col(String(254), unique=True)
    name: Mapped[str] = col(String(80))
    password_hash: Mapped[str] = col(Text)

class RefreshToken(Row, Base):
    __tablename__ = "refresh_tokens"
    user_id: Mapped[uuid.UUID] = fk("users.id")
    token_hash: Mapped[str] = col(String(64), unique=True)
    expires_at: Mapped[int]

class Workspace(Row, Base):
    __tablename__ = "workspaces"
    name: Mapped[str] = col(String(80))
    kind: Mapped[str] = col(String(20))

class Member(Row, Base):
    __tablename__ = "workspace_members"
    __table_args__ = (__import__("sqlalchemy").UniqueConstraint("workspace_id", "user_id"),)
    workspace_id: Mapped[uuid.UUID] = fk("workspaces.id")
    user_id: Mapped[uuid.UUID] = fk("users.id")
    role: Mapped[str] = col(String(10))

class Owned(Row):
    workspace_id: Mapped[uuid.UUID] = fk("workspaces.id")

class Agent(Owned, Base):
    __tablename__ = "agents"
    name: Mapped[str] = col(String(80))
    description: Mapped[str] = col(Text, default="")
    agent_type: Mapped[str] = col(String(40))
    system_prompt: Mapped[str] = col(Text)
    model_provider: Mapped[str] = col(String(40))
    model_name: Mapped[str] = col(String(100))
    temperature: Mapped[float] = col(default=0.7)
    status: Mapped[str] = col(String(10), default="inactive")
    configuration: Mapped[dict] = col(JSON, default=dict)

class Template(Row, Base):
    __tablename__ = "agent_templates"
    name: Mapped[str] = col(String(80), unique=True)
    agent_type: Mapped[str] = col(String(40))
    system_prompt: Mapped[str] = col(Text)

class Project(Owned, Base):
    __tablename__ = "projects"
    name: Mapped[str] = col(String(120))

class Task(Owned, Base):
    __tablename__ = "tasks"
    project_id: Mapped[uuid.UUID] = fk("projects.id")
    title: Mapped[str] = col(String(200))
    status: Mapped[str] = col(String(20), default="todo")

class Execution(Owned, Base):
    __tablename__ = "executions"
    agent_id: Mapped[uuid.UUID] = fk("agents.id")
    status: Mapped[str] = col(String(20))

class Activity(Owned, Base):
    __tablename__ = "activity_logs"
    user_id: Mapped[uuid.UUID] = fk("users.id")
    action: Mapped[str] = col(String(200))

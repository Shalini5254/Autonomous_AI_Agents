import uuid
from fastapi import APIRouter, Depends
from sqlalchemy import select
from ...database.session import get_db
from ...models import Workspace, Member
from ...schemas import Name, WorkspaceOut
from ..deps import current_user, check_member

router = APIRouter(prefix="/workspaces")

@router.get("", response_model=list[WorkspaceOut])
def index(user=Depends(current_user), db=Depends(get_db)):
    return db.scalars(select(Workspace).join(Member, Member.workspace_id == Workspace.id)
                      .where(Member.user_id == user.id).order_by(Workspace.created_at)).all()

@router.post("", response_model=WorkspaceOut, status_code=201)
def create(b: Name, user=Depends(current_user), db=Depends(get_db)):
    ws = Workspace(name=b.name, kind="organization")
    db.add(ws)
    db.flush()
    db.add(Member(workspace_id=ws.id, user_id=user.id, role="owner"))
    db.commit()
    return ws

@router.get("/{workspace_id}", response_model=WorkspaceOut)
def show(workspace_id: uuid.UUID, user=Depends(current_user), db=Depends(get_db)):
    check_member(db, workspace_id, user)
    return db.get(Workspace, workspace_id)

@router.patch("/{workspace_id}", response_model=WorkspaceOut)
def rename(workspace_id: uuid.UUID, b: Name, user=Depends(current_user), db=Depends(get_db)):
    check_member(db, workspace_id, user, owner=True)
    ws = db.get(Workspace, workspace_id)
    ws.name = b.name
    db.commit()
    return ws

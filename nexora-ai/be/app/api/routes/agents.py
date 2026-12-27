import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from ...database.session import get_db
from ...models import Agent, Activity, Execution, Template
from ...schemas import AgentIn, AgentOut
from ..deps import current_user, check_member

router = APIRouter()

def log(db, ws, user, action):
    db.add(Activity(workspace_id=ws, user_id=user.id, action=action))

def owned(agent_id: uuid.UUID, user=Depends(current_user), db=Depends(get_db)):
    agent = db.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Not found")
    check_member(db, agent.workspace_id, user)
    return agent

@router.get("/agent-templates")
def templates(user=Depends(current_user), db=Depends(get_db)):
    return [{"name": t.name, "agent_type": t.agent_type, "system_prompt": t.system_prompt}
            for t in db.scalars(select(Template).order_by(Template.name))]

@router.get("/agents", response_model=list[AgentOut])
def index(workspace_id: uuid.UUID, search: str = "", status: str | None = None,
          user=Depends(current_user), db=Depends(get_db)):
    check_member(db, workspace_id, user)
    query = select(Agent).filter_by(workspace_id=workspace_id)
    if search:
        query = query.where(Agent.name.icontains(search, autoescape=True))
    if status:
        query = query.filter_by(status=status)
    return db.scalars(query.order_by(Agent.created_at.desc())).all()

@router.post("/agents", response_model=AgentOut, status_code=201)
def create(workspace_id: uuid.UUID, b: AgentIn, user=Depends(current_user), db=Depends(get_db)):
    check_member(db, workspace_id, user)
    agent = Agent(workspace_id=workspace_id, **b.model_dump())
    db.add(agent)
    log(db, workspace_id, user, f"Created agent {b.name}")
    db.commit()
    db.refresh(agent)
    return agent

@router.get("/agents/{agent_id}", response_model=AgentOut)
def show(agent=Depends(owned)):
    return agent

@router.patch("/agents/{agent_id}", response_model=AgentOut)
def update(changes: dict, agent=Depends(owned), user=Depends(current_user), db=Depends(get_db)):
    current = {k: getattr(agent, k) for k in AgentIn.model_fields}
    try:
        data = AgentIn(**(current | changes))
    except ValueError as e:
        raise HTTPException(422, str(e))
    for k, v in data.model_dump().items():
        setattr(agent, k, v)
    log(db, agent.workspace_id, user, f"Updated agent {agent.name}")
    db.commit()
    db.refresh(agent)
    return agent

@router.delete("/agents/{agent_id}", status_code=204)
def destroy(agent=Depends(owned), user=Depends(current_user), db=Depends(get_db)):
    log(db, agent.workspace_id, user, f"Deleted agent {agent.name}")
    db.delete(agent)
    db.commit()

@router.get("/dashboard/overview")
def overview(workspace_id: uuid.UUID, user=Depends(current_user), db=Depends(get_db)):
    check_member(db, workspace_id, user)
    def count(model, **kw):
        return db.scalar(select(func.count()).select_from(model).filter_by(workspace_id=workspace_id, **kw))
    return {"total_agents": count(Agent), "active_agents": count(Agent, status="active"),
            "completed_tasks": count(Execution, status="completed"),
            "failed_tasks": count(Execution, status="failed")}

@router.get("/dashboard/activity")
def activity(workspace_id: uuid.UUID, user=Depends(current_user), db=Depends(get_db)):
    check_member(db, workspace_id, user)
    rows = db.scalars(select(Activity).filter_by(workspace_id=workspace_id)
                      .order_by(Activity.created_at.desc()).limit(20))
    return [{"action": a.action, "created_at": a.created_at} for a in rows]

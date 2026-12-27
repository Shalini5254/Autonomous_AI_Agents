"""seed agent templates"""
import uuid
from alembic import op
import sqlalchemy as sa

revision, down_revision, branch_labels, depends_on = "0002", "0001", None, None

table = sa.table("agent_templates", sa.column("id", sa.Uuid), sa.column("name", sa.String),
                 sa.column("agent_type", sa.String), sa.column("system_prompt", sa.Text))
NAMES = ["Research", "Data Analyst", "Developer", "Marketing", "Content Writer", "Project Manager", "Reviewer"]

def upgrade():
    op.bulk_insert(table, [{"id": uuid.uuid4(), "name": f"{n} Agent", "agent_type": n.lower().replace(" ", "_"),
        "system_prompt": f"You are a {n.lower()} agent. State assumptions and verify your work."} for n in NAMES])

def downgrade():
    op.execute(table.delete())

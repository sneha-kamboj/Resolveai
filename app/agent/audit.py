"""Purpose
-------
Record every action the agent takes, so any ticket can be traced
later: who asked, what was done, and what the result was. This is
the record a support team checks when a customer asks "what
happened with my refund?".

How it works
------------
The agent calls log_action() at each decision point (confirm
requested, action executed, escalation, cancellation). Each call
writes one row to the audit_logs table. Nothing is updated or
deleted afterwards, so the trail cannot be quietly changed.

Model needed in app/db/models.py
--------------------------------
    class AuditLog(Base):
        __tablename__ = "audit_logs"
        id = Column(Integer, primary_key=True)
        ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=True)
        customer_id = Column(Integer, nullable=False)
        action = Column(String, nullable=False)
        detail = Column(String, nullable=True)
        created_at = Column(DateTime, default=datetime.now)

Interview point
---------------
An audit log answers three questions for every action: who, when,
and what. Money-moving systems are expected to have one.
"""

from app.db.models import AuditLog


def log_action(db, ticket_id, customer_id, action, detail=""):
    """Write one audit row and return it."""
    row = AuditLog(
        ticket_id=ticket_id,
        customer_id=customer_id,
        action=action,
        detail=detail,
    )
    db.add(row)
    db.commit()
    return row


def recent_actions(db, limit=10):
    """Return the most recent audit rows, newest first."""
    return (
        db.query(AuditLog)
        .order_by(AuditLog.id.desc())
        .limit(limit)
        .all()
    )


if __name__ == "__main__":
    from app.db.base import SessionLocal

    db = SessionLocal()
    for row in recent_actions(db):
        print(row.id, "| ticket", row.ticket_id, "| customer", row.customer_id,
              "|", row.action, "|", row.detail)
    db.close()

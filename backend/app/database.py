import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import create_engine, Column, DateTime, Integer, String, Text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_SQLITE_URL = f"sqlite:///{DATA_DIR / 'hcp_crm.db'}"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)
CONNECT_ARGS = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=CONNECT_ARGS, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    hcp_name = Column(String(255), nullable=False)
    interaction_type = Column(String(100), nullable=False)
    notes = Column(Text, nullable=False)
    summary = Column(Text, nullable=False)
    priority = Column(String(50), nullable=False)
    source = Column(String(100), nullable=False)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)


def initialize_db() -> None:
    Base.metadata.create_all(engine)


def get_session() -> Session:
    return SessionLocal()


def interaction_to_dict(interaction: Interaction) -> Dict[str, Any]:
    return {
        "id": interaction.id,
        "title": interaction.title,
        "hcp_name": interaction.hcp_name,
        "interaction_type": interaction.interaction_type,
        "notes": interaction.notes,
        "summary": interaction.summary,
        "priority": interaction.priority,
        "source": interaction.source,
        "created_at": interaction.created_at,
        "updated_at": interaction.updated_at,
    }


def add_interaction(
    *,
    title: str,
    hcp_name: str,
    interaction_type: str,
    notes: str,
    priority: str,
    source: str,
) -> int:
    timestamp = datetime.utcnow()
    summary = f"{hcp_name} - {interaction_type}: {notes[:140]}"
    with get_session() as session:
        interaction = Interaction(
            title=title,
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            notes=notes,
            summary=summary,
            priority=priority,
            source=source,
            created_at=timestamp,
            updated_at=timestamp,
        )
        session.add(interaction)
        session.commit()
        session.refresh(interaction)
        return interaction.id


def get_interactions() -> List[Dict[str, Any]]:
    with get_session() as session:
        interactions = session.query(Interaction).order_by(Interaction.created_at.desc()).all()
        return [interaction_to_dict(item) for item in interactions]


def get_interaction(interaction_id: int) -> Optional[Dict[str, Any]]:
    with get_session() as session:
        interaction = session.get(Interaction, interaction_id)
        return interaction_to_dict(interaction) if interaction else None


def update_interaction(interaction_id: int, updates: Dict[str, Any]) -> bool:
    if not updates:
        return False

    with get_session() as session:
        interaction = session.get(Interaction, interaction_id)
        if not interaction:
            return False

        for field in ("title", "hcp_name", "interaction_type", "notes", "priority", "source"):
            if field in updates:
                setattr(interaction, field, updates[field])

        if "notes" in updates or "title" in updates or "hcp_name" in updates or "interaction_type" in updates:
            interaction.summary = f"{interaction.hcp_name} - {interaction.interaction_type}: {interaction.notes[:140]}"

        interaction.updated_at = datetime.utcnow()
        session.add(interaction)
        session.commit()
        return True

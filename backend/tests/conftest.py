import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.features.agents import models as agent_models  # noqa: F401
from app.features.chat import models as chat_models  # noqa: F401
from app.features.documents import models as document_models  # noqa: F401
from app.features.evaluation import models as evaluation_models  # noqa: F401
from app.features.observability import models as observability_models  # noqa: F401


@pytest.fixture
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as session:
        yield session
    Base.metadata.drop_all(engine)

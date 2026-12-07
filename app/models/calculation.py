from sqlalchemy import Column, Integer, Float, String
from app.models.user import Base
from sqlalchemy import Column, Float, ForeignKey, Integer, String

class Calculation(Base):
    __tablename__ = "calculations"

    id = Column(Integer, primary_key=True, index=True)

    a = Column(Float, nullable=False)
    b = Column(Float, nullable=False)

    type = Column(String(20), nullable=False)

    result = Column(Float, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
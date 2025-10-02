from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text, Index
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime
import os
from config import SQLALCHEMY_DATABASE_URI

Base = declarative_base()
engine = create_engine(SQLALCHEMY_DATABASE_URI, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    mobile = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    accounts = relationship("Account", back_populates="owner")

class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    account_number = Column(String, unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    balance = Column(Float, default=0.0)
    ifsc = Column(String, default="SIM0000001")
    created_at = Column(DateTime, default=datetime.utcnow)
    frozen = Column(Boolean, default=False)
    freeze_reason = Column(Text, nullable=True)

    owner = relationship("User", back_populates="accounts")
    transactions = relationship("Transaction", back_populates="account")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey('accounts.id'), index=True)
    tx_type = Column(String)  # debit/credit
    amount = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    meta = Column(Text)

    account = relationship("Account", back_populates="transactions")

class UPIRequest(Base):
    __tablename__ = "upi_requests"
    id = Column(Integer, primary_key=True)
    upi_id = Column(String)   # fake upi id like user@bank
    payer_account = Column(String)  # account_number
    payee_account = Column(String)
    amount = Column(Float)
    status = Column(String, default="INITIATED")  # INITIATED, PENDING, SUCCESS, FAILED
    created_at = Column(DateTime, default=datetime.utcnow)

Index('ix_account_number', Account.account_number)

def init_db():
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    logs_dir = os.path.join(os.path.dirname(__file__), "logs")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
    Base.metadata.create_all(engine)

if __name__ == "__main__":
    init_db()
    print("DB initialized")

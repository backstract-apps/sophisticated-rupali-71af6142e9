

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2b479846af42496b983dddf6459a3ade-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg4NDAyMTQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUyYjIzLTkyMDEtNzk2Ni1hYzE3LTkyYjU1ZWU1MjdiOCJdfSwicnciOnsibnMiOlsiMDE5ZTJiMjMtOTIwMS03OTY2LWFjMTctOTJiNTVlZTUyN2I4Il19fSwicmlkIjoiMzMzMjM5NTgtMjQ2Yy00YjJkLWJlNzQtMjQyMTVkYjU2MDVlIn0.5CtfYvCGnCGBj2Qd4JAEFgJnlthFuuhlQRl5MBIuZZrIB_VxnG3GYBymQmp2ONvEEedBOtwmuDXIWKP3rUzzBQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


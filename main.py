from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlmodel import SQLModel, Field, create_engine, Session, select

app = FastAPI(
    title="API Nama Nabi dan Rasul",
    description="API untuk informasi tentang Nabi dan Rasul dalam Islam",
    version="1.0.0"
)

# Koneksi ke PostgreSQL
DATABASE_URL = "postgresql://postgres:mysecretpassword@host.docker.internal:5433/rasul_db"
engine = create_engine(DATABASE_URL, echo=True)


# Model utama dengan SQLModel
class NabiRasul(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nama: str
    gelar: str
    urutan: int
    kisah_penting: str


# Model untuk update (PATCH)
class NabiRasulUpdate(BaseModel):
    nama: Optional[str] = None
    gelar: Optional[str] = None
    urutan: Optional[int] = None
    kisah_penting: Optional[str] = None


# Create table on startup
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Selamat datang di API Nama Nabi dan Rasul",
        "endpoints": {
            "get_all_nabi": "/nabi",
            "get_nabi": "/nabi/{id}",
            "create_nabi": "/nabi",
            "update_nabi": "/nabi/{id}",
            "patch_nabi": "/nabi/{id}",
            "delete_nabi": "/nabi/{id}"
        }
    }


@app.get("/nabi", tags=["Nabi dan Rasul"], response_model=List[NabiRasul])
async def get_all_nabi():
    with Session(engine) as session:
        result = session.exec(select(NabiRasul)).all()
        return result


@app.get("/nabi/{nabi_id}", tags=["Nabi dan Rasul"], response_model=NabiRasul)
async def get_nabi(nabi_id: int):
    with Session(engine) as session:
        nabi = session.get(NabiRasul, nabi_id)
        if not nabi:
            raise HTTPException(status_code=404, detail="Nabi/Rasul tidak ditemukan")
        return nabi


@app.post("/nabi", tags=["Nabi dan Rasul"], status_code=status.HTTP_201_CREATED, response_model=NabiRasul)
async def create_nabi(nabi: NabiRasul):
    with Session(engine) as session:
        session.add(nabi)
        session.commit()
        session.refresh(nabi)
        return nabi


@app.put("/nabi/{nabi_id}", tags=["Nabi dan Rasul"], response_model=NabiRasul)
async def update_nabi(nabi_id: int, data: NabiRasul):
    with Session(engine) as session:
        nabi = session.get(NabiRasul, nabi_id)
        if not nabi:
            raise HTTPException(status_code=404, detail="Nabi/Rasul tidak ditemukan")
        nabi.nama = data.nama
        nabi.gelar = data.gelar
        nabi.urutan = data.urutan
        nabi.kisah_penting = data.kisah_penting
        session.add(nabi)
        session.commit()
        session.refresh(nabi)
        return nabi


@app.patch("/nabi/{nabi_id}", tags=["Nabi dan Rasul"], response_model=NabiRasul)
async def partial_update_nabi(nabi_id: int, update: NabiRasulUpdate):
    with Session(engine) as session:
        nabi = session.get(NabiRasul, nabi_id)
        if not nabi:
            raise HTTPException(status_code=404, detail="Nabi/Rasul tidak ditemukan")

        update_data = update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(nabi, key, value)

        session.add(nabi)
        session.commit()
        session.refresh(nabi)
        return nabi


@app.delete("/nabi/{nabi_id}", tags=["Nabi dan Rasul"])
async def delete_nabi(nabi_id: int):
    with Session(engine) as session:
        nabi = session.get(NabiRasul, nabi_id)
        if not nabi:
            raise HTTPException(status_code=404, detail="Nabi/Rasul tidak ditemukan")
        session.delete(nabi)
        session.commit()
        return {
            "message": "Nabi/Rasul berhasil dihapus",
            "id": nabi_id
        }

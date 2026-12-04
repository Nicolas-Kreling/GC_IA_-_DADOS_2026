from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy import func
from sqlmodel import Field, Session, SQLModel, create_engine, select

DATABASE_URL = "sqlite:///cidadela.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


# ---------------------------------------------------------------- Modelos
class CasaBase(SQLModel):
    nome: str = Field(min_length=1)
    lema: Optional[str] = None
    regiao: Optional[str] = None


class Casa(CasaBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class PersonagemBase(SQLModel):
    nome: str = Field(min_length=1)  # obrigatório
    casa: str = Field(min_length=1)  # obrigatório (ex.: Stark, Lannister, Targaryen)
    titulo: Optional[str] = None  # opcional (ex.: "Rei do Norte")
    idade: Optional[int] = Field(default=None, ge=0)  # opcional, não pode ser negativa
    vivo: bool = True  # padrão true


class Personagem(PersonagemBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)  # gerado automaticamente
    casa_id: Optional[int] = Field(default=None, foreign_key="casa.id")  # Nível 3


# ---------------------------------------------------------------- Infra
def get_session():
    with Session(engine) as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(
    title="A Cidadela de Westeros",
    lifespan=lifespan,
    telemetry={"auto_configure": False},
)


def achar_casa_id(session: Session, nome_casa: str) -> Optional[int]:
    """Liga o personagem à entidade Casa quando existe uma com o mesmo nome."""
    casa = session.exec(
        select(Casa).where(func.lower(Casa.nome) == nome_casa.lower())
    ).first()
    return casa.id if casa else None


# ---------------------------------------------------------------- Nível 1 e 2: personagens
@app.post("/personagens", response_model=Personagem, status_code=status.HTTP_201_CREATED)
def criar_personagem(dados: PersonagemBase, session: Session = Depends(get_session)):
    personagem = Personagem.model_validate(dados)
    personagem.casa_id = achar_casa_id(session, personagem.casa)
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return personagem


@app.get("/personagens", response_model=list[Personagem])
def listar_personagens(
    casa: Optional[str] = None,  # filtro opcional ?casa=Stark
    offset: int = Query(0, ge=0),  # Nível 3: paginação
    limit: int = Query(100, ge=1, le=100),
    session: Session = Depends(get_session),
):
    consulta = select(Personagem)
    if casa:
        consulta = consulta.where(func.lower(Personagem.casa) == casa.lower())
    return session.exec(consulta.offset(offset).limit(limit)).all()


@app.get("/personagens/{personagem_id}", response_model=Personagem)
def buscar_personagem(personagem_id: int, session: Session = Depends(get_session)):
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    return personagem


@app.put("/personagens/{personagem_id}", response_model=Personagem)
def atualizar_personagem(
    personagem_id: int,
    dados: PersonagemBase,
    session: Session = Depends(get_session),
):
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    for campo, valor in dados.model_dump().items():
        setattr(personagem, campo, valor)
    personagem.casa_id = achar_casa_id(session, personagem.casa)
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return personagem


@app.delete("/personagens/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_personagem(personagem_id: int, session: Session = Depends(get_session)):
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    session.delete(personagem)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- Nível 3: casas
@app.post("/casas", response_model=Casa, status_code=status.HTTP_201_CREATED)
def criar_casa(dados: CasaBase, session: Session = Depends(get_session)):
    casa = Casa.model_validate(dados)
    session.add(casa)
    session.commit()
    session.refresh(casa)
    # liga personagens que já existiam com esse nome de casa
    pendentes = session.exec(
        select(Personagem).where(
            func.lower(Personagem.casa) == casa.nome.lower(),
            Personagem.casa_id == None,  # noqa: E711
        )
    ).all()
    for p in pendentes:
        p.casa_id = casa.id
        session.add(p)
    session.commit()
    return casa


@app.get("/casas", response_model=list[Casa])
def listar_casas(session: Session = Depends(get_session)):
    return session.exec(select(Casa)).all()


@app.get("/casas/{casa_id}", response_model=Casa)
def buscar_casa(casa_id: int, session: Session = Depends(get_session)):
    casa = session.get(Casa, casa_id)
    if casa is None:
        raise HTTPException(status_code=404, detail="Casa não encontrada")
    return casa


@app.get("/casas/{casa_id}/personagens", response_model=list[Personagem])
def personagens_da_casa(casa_id: int, session: Session = Depends(get_session)):
    if session.get(Casa, casa_id) is None:
        raise HTTPException(status_code=404, detail="Casa não encontrada")
    return session.exec(select(Personagem).where(Personagem.casa_id == casa_id)).all()

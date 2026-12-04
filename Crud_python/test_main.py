import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from main import app, get_session


@pytest.fixture(name="client")
def client_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def session_override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = session_override
    yield TestClient(app)
    app.dependency_overrides.clear()


ARYA = {
    "nome": "Arya Stark",
    "casa": "Stark",
    "titulo": "Ninguém",
    "idade": 18,
    "vivo": True,
}


def test_criar_personagem(client):
    r = client.post("/personagens", json=ARYA)
    assert r.status_code == 201
    assert r.json()["id"] == 1


def test_vivo_padrao_true(client):
    r = client.post("/personagens", json={"nome": "Jon Snow", "casa": "Stark"})
    assert r.status_code == 201
    assert r.json()["vivo"] is True


def test_validacao_422(client):
    assert client.post("/personagens", json={"casa": "Stark"}).status_code == 422
    assert client.post("/personagens", json={"nome": "X"}).status_code == 422
    assert (
        client.post(
            "/personagens", json={"nome": "X", "casa": "Stark", "idade": -1}
        ).status_code
        == 422
    )


def test_listar_e_filtrar_por_casa(client):
    client.post("/personagens", json=ARYA)
    client.post("/personagens", json={"nome": "Tyrion", "casa": "Lannister"})
    assert len(client.get("/personagens").json()) == 2
    filtrados = client.get("/personagens?casa=Stark").json()
    assert len(filtrados) == 1 and filtrados[0]["nome"] == "Arya Stark"


def test_paginacao(client):
    for i in range(5):
        client.post("/personagens", json={"nome": f"P{i}", "casa": "Stark"})
    r = client.get("/personagens?offset=2&limit=2").json()
    assert [p["nome"] for p in r] == ["P2", "P3"]


def test_buscar_404(client):
    assert client.get("/personagens/999").status_code == 404


def test_atualizar(client):
    client.post("/personagens", json=ARYA)
    r = client.put("/personagens/1", json={**ARYA, "vivo": False})
    assert r.status_code == 200 and r.json()["vivo"] is False
    assert client.put("/personagens/999", json=ARYA).status_code == 404


def test_remover(client):
    client.post("/personagens", json=ARYA)
    assert client.delete("/personagens/1").status_code == 204
    assert client.delete("/personagens/1").status_code == 404


def test_casa_ligada_ao_personagem(client):
    casa = client.post(
        "/casas",
        json={"nome": "Stark", "lema": "O inverno está chegando", "regiao": "Norte"},
    ).json()
    p = client.post("/personagens", json=ARYA).json()
    assert p["casa_id"] == casa["id"]
    lista = client.get(f"/casas/{casa['id']}/personagens").json()
    assert len(lista) == 1
    assert client.get("/casas/999/personagens").status_code == 404

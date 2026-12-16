import httpx

from pydantic import BaseModel, Field, ValidationError

BASE_URL = "https://jsonplaceholder.typicode.com/"
TIMEOUT = 10


class NuevoPost(BaseModel):
    userId: int = Field(gt=0)
    title: str = Field(min_length=1)
    body: str


class Post(NuevoPost):
    id: int


def crear_post(nuevo: NuevoPost, base_url: str = BASE_URL) -> Post:
    r = httpx.post(f"{base_url}posts", json=nuevo.model_dump(), timeout=TIMEOUT)
    r.raise_for_status()
    if r.status_code != 201:
        raise ValueError(f"Se esperaba 201 y llegó {r.status_code}")
    return Post.model_validate(r.json())


if __name__ == "__main__":
    try:
        post = crear_post(
            NuevoPost(userId=1, title="Factura recibida", body="prueba cuerpo")
        )
    except httpx.HTTPStatusError as e:
        print(f"Error {e.response.status_code}")
    else:
        print(f"Creado post {post.id}: {post.title}")

    try:
        post = crear_post(
            NuevoPost(
                userId=1,
                title="Factura recibida",
                body="prueba cuerpo",
            ),
            base_url="https://api.no-existe.invalid",
        )
    except httpx.RequestError as e:
        print(f"Error de conexión: {type(e).__name__}")
    else:
        print(f"Creado post {post.id}: {post.title}")

    try:
        post = crear_post(
            NuevoPost(
                userId=0,
                title="",
                body="prueba cuerpo",
            )
        )
    except ValidationError as e:
        print(f"Datos no válidos: {e.error_count()} errores")
    else:
        print(f"Creado post {post.id}: {post.title}")

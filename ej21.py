import typing

import httpx

BASE_URL = "https://jsonplaceholder.typicode.com/"
TIMEOUT = 10


def obtener_usuario(user_id: int) -> dict[str, typing.Any]:
    r = httpx.get(f"{BASE_URL}users/{user_id}", timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def obtener_posts(user_id: int) -> list[dict[str, typing.Any]]:
    r = httpx.get(
        f"{BASE_URL}posts",
        params={"userId": user_id},
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    return r.json()


def mostrar_usuario(user_id: int) -> None:
    try:
        usuario = obtener_usuario(user_id)
        posts = obtener_posts(user_id)
    except httpx.HTTPStatusError as e:
        print(f"Error {e.response.status_code}: usuario {user_id} no encontrado")
    else:
        print(f"Usuario: {usuario['name']}")
        print(f"Email: {usuario['email']}")
        print(f"Número de posts: {len(posts)}")
        print("Posts:")
        for i, post in enumerate(posts[:3], start=1):
            print(f"{i} - {post['title']}")


if __name__ == "__main__":
    mostrar_usuario(1)
    mostrar_usuario(999)

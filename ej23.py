import time

import httpx

TIMEOUT = 10


def get_con_reintentos(
    client: httpx.Client, ruta: str, intentos: int = 3, espera: float = 1.0
) -> httpx.Response:
    for n in range(1, intentos + 1):
        try:
            r = client.get(ruta)
            r.raise_for_status()
            return r  # éxito: sale de la función
        except httpx.HTTPStatusError as e:
            if e.response.status_code < 500:  # 4xx: fallo nuestro, no se reintenta
                raise
            motivo = str(e.response.status_code)  # 5xx: reintentable
            if n == intentos:
                raise
        except httpx.RequestError as e:
            motivo = type(e).__name__  # sin respuesta: reintentable
            if n == intentos:
                raise
        # solo se llega aquí si hubo un fallo reintentable y quedan intentos
        print(f"Intento {n} fallido ({motivo}), reintento en {espera} s")
        time.sleep(espera)
        espera *= 2
    raise RuntimeError("No debería llegar aquí")  # para mypy


if __name__ == "__main__":
    cabeceras = {"User-Agent": "ej23-carlos"}

    # a) Un mismo cliente para dos peticiones
    with httpx.Client(
        base_url="https://jsonplaceholder.typicode.com",
        timeout=TIMEOUT,
        headers=cabeceras,
    ) as client:
        try:
            for user_id in (1, 2):
                usuario = get_con_reintentos(client, f"/users/{user_id}").json()
                print(f"Usuario {usuario['id']}: {usuario['name']}")
        except httpx.HTTPError as e:
            print(f"Error: {type(e).__name__}")

    with httpx.Client(
        base_url="https://httpbin.org", timeout=TIMEOUT, headers=cabeceras
    ) as client:
        # b) 5xx: reintenta y al final falla
        try:
            get_con_reintentos(client, "/status/503")
        except httpx.HTTPStatusError as e:
            print(f"Fallo definitivo: {e.response.status_code}")
        except httpx.RequestError as e:
            print(f"Fallo definitivo: {type(e).__name__}")

        # c) 4xx: falla a la primera, sin reintentos
        try:
            get_con_reintentos(client, "/status/404")
        except httpx.HTTPStatusError as e:
            print(f"Error {e.response.status_code} sin reintentos")

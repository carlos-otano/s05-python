import asyncio
import time

import httpx

URL = "https://httpbin.org/delay/1"  # el servidor tarda 1 s en responder
N = 5
TIMEOUT = 15


def secuencial() -> None:
    with httpx.Client(timeout=TIMEOUT) as client:
        for i in range(1, N + 1):
            client.get(URL).raise_for_status()
            print(f"  secuencial: petición {i} terminada")


async def una_peticion(client: httpx.AsyncClient, i: int) -> int:
    r = await client.get(URL)  # mientras espera, Python atiende las otras
    r.raise_for_status()
    print(f"  concurrente: petición {i} terminada")
    return r.status_code


async def concurrente() -> list[int]:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        tareas = [una_peticion(client, i) for i in range(1, N + 1)]
        return await asyncio.gather(*tareas)


if __name__ == "__main__":
    inicio = time.perf_counter()
    secuencial()
    print(f"Secuencial: {time.perf_counter() - inicio:.1f} s\n")

    inicio = time.perf_counter()
    codigos = asyncio.run(concurrente())
    print(f"Concurrente: {time.perf_counter() - inicio:.1f} s -> códigos {codigos}")

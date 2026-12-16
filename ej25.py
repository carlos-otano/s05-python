import httpx
from pydantic import BaseModel

BASE_URL = "http://localhost:11434"
MODELO = "llama3.2:3b"
TIMEOUT = 120


class RespuestaOllama(BaseModel):
    model: str
    response: str
    total_duration: int  # nanosegundos
    eval_count: int  # tokens generados


def preguntar(
    client: httpx.Client, prompt: str, modelo: str = MODELO
) -> RespuestaOllama:
    r = client.post(
        "/api/generate",
        json={"model": modelo, "prompt": prompt, "stream": False},
    )
    r.raise_for_status()
    return RespuestaOllama.model_validate(r.json())


if __name__ == "__main__":
    with httpx.Client(base_url=BASE_URL, timeout=TIMEOUT) as client:
        # a) Pregunta normal
        try:
            r = preguntar(client, "Resume en una frase qué es una factura.")
        except httpx.HTTPError as e:
            print(f"No se pudo consultar a Ollama: {type(e).__name__}")
        else:
            segundos = round(r.total_duration / 1_000_000_000, 1)
            print(r.response)
            print(f"({segundos} s, {r.eval_count} tokens)")

        # b) Modelo que no existe
        modelo = "no-existe"
        try:
            preguntar(client, "Hola", modelo=modelo)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                print(f"Modelo no encontrado: {modelo}")
            else:
                raise

    # c) Ollama no arrancado
    with httpx.Client(base_url="http://localhost:9999", timeout=TIMEOUT) as client:
        try:
            preguntar(client, "Hola")
        except httpx.RequestError as e:
            print(f"Ollama no está arrancado: {type(e).__name__}")

"""A matemática da demonstração: pixels, vetores, PCA e distância."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps

TAMANHO = (64, 64)
EXTENSOES = {".jpg", ".jpeg", ".png", ".bmp", ".pgm"}
DETECTOR = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def abrir_foto(caminho):
    with Image.open(caminho) as foto:
        return ImageOps.exif_transpose(foto).convert("RGB")


def vetorizar(foto):
    """Recorta um rosto e devolve seus 4096 pixels como um vetor."""
    cinza = np.array(foto.convert("L"))
    rostos = DETECTOR.detectMultiScale(cinza, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    if len(rostos) != 1:
        raise ValueError("Use uma foto frontal, bem iluminada, com exatamente um rosto visível.")
    x, y, w, h = rostos[0]
    recorte = cinza[y:y+h, x:x+w]
    pequena = cv2.resize(recorte, TAMANHO, interpolation=cv2.INTER_AREA)
    return pequena.flatten().astype(np.float32) / 255


def comparar_duas(foto1, foto2):
    """Compara dois vetores em um PCA ajustado somente ao par de imagens."""
    X = np.array([vetorizar(foto1), vetorizar(foto2)])
    if np.array_equal(X[0], X[1]):
        return 0.0, 0

    A = X - X.mean(axis=0)
    _, _, Vt = np.linalg.svd(A, full_matrices=False)
    Z = A @ Vt[:1].T  # Duas imagens centralizadas têm posto máximo igual a 1.
    distancia = float(np.linalg.norm(Z[0] - Z[1]))
    return distancia, 1


def comparar(foto, pasta):
    """Ajusta PCA nas referências e procura a menor distância euclidiana."""
    caminhos = sorted(p for p in Path(pasta).glob("*/*") if p.suffix.lower() in EXTENSOES)
    if len(caminhos) < 2:
        raise ValueError("Cadastre pelo menos duas fotos de referência. Elas podem ser da mesma pessoa.")

    X = np.array([vetorizar(abrir_foto(p)) for p in caminhos])
    consulta = vetorizar(foto)

    # 1. Centralização: subtrai a média das imagens de referência.
    media = X.mean(axis=0)
    X_centralizada = X - media

    # 2. PCA pela SVD: escolhe até cinco direções principais não nulas.
    _, s, Vt = np.linalg.svd(X_centralizada, full_matrices=False)
    posto = np.count_nonzero(s > s[0] * 1e-6)
    k = min(5, len(X) - 1, posto)
    if k == 0:
        raise ValueError("As referências são iguais. Cadastre fotos diferentes.")
    componentes = Vt[:k]

    # 3. Projeção: representa cada foto por k coordenadas.
    treino = X_centralizada @ componentes.T
    teste = (consulta - media) @ componentes.T

    # 4. Distância: escolhe a referência mais próxima no espaço PCA.
    distancias = np.linalg.norm(treino - teste, axis=1)
    i = int(np.argmin(distancias))
    variancia = float(np.sum(s[:k]**2) / np.sum(s**2))
    return caminhos[i], float(distancias[i]), k, variancia

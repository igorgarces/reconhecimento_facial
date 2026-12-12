"""Interface: cadastro de fotos e comparação com arquivo ou câmera."""
from pathlib import Path
from uuid import uuid4
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from PIL import Image, ImageTk

from reconhecimento import abrir_foto, vetorizar, comparar
from camera import capturar

PASTA = Path(__file__).resolve().parent / "fotos"
PASTA.mkdir(exist_ok=True)
TIPOS = [("Imagens", "*.jpg *.jpeg *.png *.bmp *.pgm")]


def nome_participante():
    nome = simpledialog.askstring("Cadastro", "Digite o nome ou apelido do participante:", parent=janela)
    if nome is None:
        return None
    nome = nome.strip()
    if not nome or not all(c.isalnum() or c in " -_" for c in nome):
        raise ValueError("Use apenas letras, números, espaços, hífen ou sublinhado.")
    return nome


def salvar(foto, nome):
    vetorizar(foto)  # Verifico se há um único rosto antes de cadastrar.
    pasta = PASTA / nome
    pasta.mkdir(exist_ok=True)
    foto.convert("RGB").save(pasta / f"{uuid4().hex}.jpg", quality=95)


def exibir(painel, foto):
    copia = foto.copy()
    copia.thumbnail((370, 300), Image.Resampling.LANCZOS)
    painel.imagem = ImageTk.PhotoImage(copia)
    painel.configure(image=painel.imagem, text="")


def cadastrar_arquivos():
    nome = nome_participante()
    if not nome:
        return
    arquivos = filedialog.askopenfilenames(title="Selecione as fotos de referência", filetypes=TIPOS, parent=janela)
    total = 0
    recusadas = 0
    for caminho in arquivos:
        try:
            foto = abrir_foto(caminho)
            salvar(foto, nome)
            total += 1
            exibir(painel_teste, foto)
        except (ValueError, OSError):
            recusadas += 1
    status.set(f"{total} foto(s) cadastrada(s) para {nome}. Recusadas: {recusadas}.")


def cadastrar_camera():
    nome = nome_participante()
    if not nome:
        return
    foto = capturar()
    if foto is not None:
        salvar(foto, nome)
        exibir(painel_teste, foto)
        status.set(f"Foto cadastrada para {nome}.")


def mostrar_resultado(foto):
    caminho, distancia, k, variancia = comparar(foto, PASTA)
    exibir(painel_teste, foto)
    exibir(painel_ref, abrir_foto(caminho))
    status.set(f"Referência mais próxima: {caminho.parent.name}\n"
               f"Distância: {distancia:.3f} | PCA: 4096 → {k} componentes | Variância: {variancia:.1%}")


def comparar_arquivo():
    caminho = filedialog.askopenfilename(title="Selecione uma imagem de teste", filetypes=TIPOS, parent=janela)
    if caminho:
        mostrar_resultado(abrir_foto(caminho))


def comparar_camera():
    foto = capturar()
    if foto is not None:
        mostrar_resultado(foto)


def executar(acao):
    try:
        acao()
    except (ValueError, OSError, RuntimeError) as erro:
        messagebox.showerror("Não foi possível concluir", str(erro), parent=janela)


def main():
    global janela, painel_teste, painel_ref, status
    janela = tk.Tk()
    janela.title("Reconhecimento facial | PCA")
    janela.geometry("850x620")
    janela.minsize(780, 550)
    ttk.Label(janela, text="Reconhecimento facial com PCA", font=("Segoe UI", 20, "bold")).pack(pady=(18, 6))
    ttk.Label(janela, text="Cadastre referências e compare uma nova foto.").pack()

    acoes = ttk.Frame(janela)
    acoes.pack(pady=16)
    for coluna, (titulo, cadastro, consulta) in enumerate([
        ("1. Fotos do computador", cadastrar_arquivos, comparar_arquivo),
        ("2. Câmera ao vivo", cadastrar_camera, comparar_camera),
    ]):
        quadro = ttk.LabelFrame(acoes, text=titulo, padding=12)
        quadro.grid(row=0, column=coluna, padx=10)
        ttk.Button(quadro, text="Cadastrar foto", command=lambda f=cadastro: executar(f)).pack(side="left", padx=5)
        ttk.Button(quadro, text="Comparar foto", command=lambda f=consulta: executar(f)).pack(side="left", padx=5)

    imagens = ttk.Frame(janela)
    imagens.pack(fill="both", expand=True, padx=20)
    for coluna in range(2):
        imagens.columnconfigure(coluna, weight=1, uniform="foto")
    imagens.rowconfigure(1, weight=1)
    ttk.Label(imagens, text="Foto enviada", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, pady=4)
    ttk.Label(imagens, text="Referência mais próxima", font=("Segoe UI", 12, "bold")).grid(row=0, column=1, pady=4)
    painel_teste = tk.Label(imagens, text="Aguardando foto", bg="#e9edf2", fg="#536273")
    painel_ref = tk.Label(imagens, text="Aguardando comparação", bg="#e9edf2", fg="#536273")
    painel_teste.grid(row=1, column=0, sticky="nsew", padx=5)
    painel_ref.grid(row=1, column=1, sticky="nsew", padx=5)
    status = tk.StringVar(value="Cadastre ao menos dois participantes. Use fotos frontais com iluminação semelhante.")
    ttk.Label(janela, textvariable=status, font=("Segoe UI", 11), anchor="center", justify="center", wraplength=760).pack(pady=15)
    ttk.Label(janela, text="Experimento didático: uma menor distância indica uma foto mais parecida.").pack(pady=(0, 12))
    janela.mainloop()


if __name__ == "__main__":
    main()

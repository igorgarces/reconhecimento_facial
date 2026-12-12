"""Interface: cadastro de fotos e comparação com arquivo ou câmera."""
from pathlib import Path
from uuid import uuid4
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from PIL import Image, ImageTk

from reconhecimento import abrir_foto, vetorizar, comparar, comparar_duas, EXTENSOES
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
    vetorizar(foto)  # Valida a presença de um único rosto.
    pasta = PASTA / nome
    pasta.mkdir(exist_ok=True)
    foto.convert("RGB").save(pasta / f"{uuid4().hex}.jpg", quality=95)


def listar_fotos(nome):
    """Lista as referências do participante, da mais recente à mais antiga."""
    return sorted(
        (p for p in (PASTA / nome).glob("*") if p.is_file() and p.suffix.lower() in EXTENSOES),
        key=lambda p: (p.stat().st_mtime_ns, p.name), reverse=True,
    )


def resumo_cadastros():
    participantes = []
    for pasta in sorted(PASTA.iterdir()):
        if pasta.is_dir():
            total = len(listar_fotos(pasta.name))
            if total:
                participantes.append(f"{pasta.name}: {total}")
    return "Fotos cadastradas: " + (" | ".join(participantes) or "nenhuma")


def exibir(painel, foto):
    copia = foto.copy()
    copia.thumbnail((370, 300), Image.Resampling.LANCZOS)
    painel.imagem = ImageTk.PhotoImage(copia)
    painel.configure(image=painel.imagem, text="")


def mostrar_cadastro(nome, adicionadas, recusadas=0):
    """Apresenta as duas referências mais recentes e o total armazenado."""
    fotos = listar_fotos(nome)
    titulo_teste.config(text="Última foto cadastrada")
    titulo_ref.config(text="Foto anterior do participante")
    if fotos:
        exibir(painel_teste, abrir_foto(fotos[0]))
        if len(fotos) > 1:
            exibir(painel_ref, abrir_foto(fotos[1]))
        else:
            painel_ref.configure(image="", text="Cadastre outra foto do mesmo participante")
            painel_ref.imagem = None
    else:
        for painel in (painel_teste, painel_ref):
            painel.configure(image="", text="Nenhuma referência cadastrada")
            painel.imagem = None
    resumo.set(resumo_cadastros())
    status.set(f"{nome}: {adicionadas} foto(s) adicionada(s) | {len(fotos)} no total | {recusadas} recusada(s)")


def cadastrar_arquivos():
    nome = nome_participante()
    if not nome:
        return
    arquivos = filedialog.askopenfilenames(title="Selecione as fotos de referência", filetypes=TIPOS, parent=janela)
    if not arquivos:
        return
    total = 0
    recusadas = 0
    for caminho in arquivos:
        try:
            foto = abrir_foto(caminho)
            salvar(foto, nome)
            total += 1
        except (ValueError, OSError):
            recusadas += 1
    mostrar_cadastro(nome, total, recusadas)


def cadastrar_camera():
    nome = nome_participante()
    if not nome:
        return
    foto = capturar()
    if foto is not None:
        salvar(foto, nome)
        mostrar_cadastro(nome, 1)


def mostrar_resultado(foto):
    caminho, distancia, k, variancia = comparar(foto, PASTA)
    titulo_teste.config(text="Foto enviada")
    titulo_ref.config(text="Referência mais próxima")
    exibir(painel_teste, foto)
    exibir(painel_ref, abrir_foto(caminho))
    mensagem = (f"Referência mais próxima: {caminho.parent.name}\n"
                f"Distância: {distancia:.3f} | PCA: 4096 → {k} componentes | Variância: {variancia:.1%}")
    participantes = sum(1 for pasta in PASTA.iterdir() if pasta.is_dir() and listar_fotos(pasta.name))
    if participantes == 1:
        mensagem += "\nUm participante cadastrado: comparação de similaridade entre fotos."
    status.set(mensagem)


def comparar_arquivo():
    caminho = filedialog.askopenfilename(title="Selecione uma imagem de teste", filetypes=TIPOS, parent=janela)
    if caminho:
        mostrar_resultado(abrir_foto(caminho))


def comparar_duas_fotos():
    primeiro = filedialog.askopenfilename(title="Selecione a primeira foto", filetypes=TIPOS, parent=janela)
    if not primeiro:
        return
    segundo = filedialog.askopenfilename(title="Selecione a segunda foto", filetypes=TIPOS, parent=janela)
    if not segundo:
        return

    foto1, foto2 = abrir_foto(primeiro), abrir_foto(segundo)
    distancia, k = comparar_duas(foto1, foto2)
    titulo_teste.config(text="Foto 1")
    titulo_ref.config(text="Foto 2")
    exibir(painel_teste, foto1)
    exibir(painel_ref, foto2)
    status.set(f"Distância entre as duas fotos: {distancia:.3f} | PCA do par: {k} componente(s)\n"
               "Menor distância indica maior semelhança dos pixels; não determina identidade.")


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
    global janela, painel_teste, painel_ref, status, resumo, titulo_teste, titulo_ref
    janela = tk.Tk()
    janela.title("Reconhecimento facial | PCA")
    janela.geometry("850x620")
    janela.minsize(780, 550)
    ttk.Label(janela, text="Reconhecimento facial com PCA", font=("Segoe UI", 20, "bold")).pack(pady=(18, 6))
    ttk.Label(janela, text="Compare duas fotos diretamente ou utilize referências cadastradas.").pack()

    acoes = ttk.Frame(janela)
    acoes.pack(pady=16)
    for coluna, (titulo, cadastro, consulta) in enumerate([
        ("1. Fotos do computador", cadastrar_arquivos, comparar_arquivo),
        ("2. Câmera ao vivo", cadastrar_camera, comparar_camera),
    ]):
        quadro = ttk.LabelFrame(acoes, text=titulo, padding=12)
        quadro.grid(row=0, column=coluna, padx=10)
        ttk.Button(quadro, text="Cadastrar foto", command=lambda f=cadastro: executar(f)).pack(side="left", padx=5)
        ttk.Button(quadro, text="Comparar com cadastro", command=lambda f=consulta: executar(f)).pack(side="left", padx=5)
        if coluna == 0:
            ttk.Button(quadro, text="Comparar duas fotos", command=lambda: executar(comparar_duas_fotos)).pack(side="left", padx=5)

    imagens = ttk.Frame(janela)
    imagens.pack(fill="both", expand=True, padx=20)
    for coluna in range(2):
        imagens.columnconfigure(coluna, weight=1, uniform="foto")
    imagens.rowconfigure(1, weight=1)
    titulo_teste = ttk.Label(imagens, text="Foto enviada", font=("Segoe UI", 12, "bold"))
    titulo_ref = ttk.Label(imagens, text="Referência mais próxima", font=("Segoe UI", 12, "bold"))
    titulo_teste.grid(row=0, column=0, pady=4)
    titulo_ref.grid(row=0, column=1, pady=4)
    painel_teste = tk.Label(imagens, text="Aguardando foto", bg="#e9edf2", fg="#536273")
    painel_ref = tk.Label(imagens, text="Aguardando comparação", bg="#e9edf2", fg="#536273")
    painel_teste.grid(row=1, column=0, sticky="nsew", padx=5)
    painel_ref.grid(row=1, column=1, sticky="nsew", padx=5)
    status = tk.StringVar(value="Compare duas fotos ou cadastre pelo menos duas referências, inclusive da mesma pessoa.")
    ttk.Label(janela, textvariable=status, font=("Segoe UI", 11), anchor="center", justify="center", wraplength=760).pack(pady=15)
    resumo = tk.StringVar(value=resumo_cadastros())
    ttk.Label(janela, textvariable=resumo, anchor="center", justify="center", wraplength=760).pack(pady=(0, 8))
    ttk.Label(janela, text="Experimento didático: uma menor distância indica uma foto mais parecida.").pack(pady=(0, 12))
    janela.mainloop()


if __name__ == "__main__":
    main()

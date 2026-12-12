# Fundamentação matemática e implementação

## 1. Objetivo e notação

O experimento investiga a representação numérica de faces por intensidades de pixels e sua comparação em um subespaço de menor dimensão. A abordagem deriva do método das eigenfaces (Turk e Pentland, 1991). Utiliza-se uma classificação por vizinho mais próximo em coordenadas PCA, com referências rotuladas por participante.

| Símbolo | Definição |
|---|---|
| $n$ | Quantidade de fotografias de referência. |
| $p=64\cdot64=4096$ | Dimensão de cada vetor de imagem. |
| $X\in\mathbb R^{n\times p}$ | Matriz de referências, uma fotografia por linha. |
| $x\in\mathbb R^{1\times p}$ | Vetor da imagem de consulta. |
| $\mu\in\mathbb R^{1\times p}$ | Vetor médio das referências. |
| $k$ | Quantidade de componentes principais selecionadas. |

## 2. Vetorização e normalização

**Função:** `vetorizar(foto)`, em `reconhecimento.py`.

O detector Haar do OpenCV localiza um único rosto na imagem em tons de cinza. O recorte facial é redimensionado para uma matriz $G\in\{0,\ldots,255\}^{64\times64}$. Em seguida, organizam-se os elementos por linhas e normalizam-se os valores:

$$x=\frac{\operatorname{vec}(G)}{255}\in[0,1]^{4096}.$$

```python
cinza = np.array(foto.convert("L"))
rostos = DETECTOR.detectMultiScale(cinza, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
x, y, w, h = rostos[0]
recorte = cinza[y:y+h, x:x+w]
pequena = cv2.resize(recorte, TAMANHO, interpolation=cv2.INTER_AREA)
return pequena.flatten().astype(np.float32) / 255
```

A representação vetorial permite operações algébricas sobre imagens de dimensões uniformes. A divisão por 255 define uma escala comum, mas não elimina diferenças de iluminação. A detecção facial antecede o PCA; quando não encontra exatamente um rosto, o programa interrompe o processamento.

## 3. Matriz de dados e centralização

**Função:** `comparar(foto, pasta)`.

Cada referência corresponde a uma linha da matriz $X$. A consulta é vetorizada separadamente e não participa do ajuste do PCA.

O ajuste exige ao menos duas referências, independentemente de seus rótulos. Com apenas um participante, a comparação determina a referência mais próxima sem distinguir identidades entre participantes.

$$X=\begin{bmatrix}x_1\\x_2\\\vdots\\x_n\end{bmatrix},\quad \mu=\frac{1}{n}\sum_{i=1}^{n}x_i,\quad A=X-\mathbf{1}_n\mu.$$

```python
X = np.array([vetorizar(abrir_foto(p)) for p in caminhos])
consulta = vetorizar(foto)
media = X.mean(axis=0)
X_centralizada = X - media
```

A média é calculada por coluna, pela posição correspondente do pixel nas referências. A matriz centralizada $A$ contém desvios em relação à imagem média. A soma de suas linhas é nula, implicando $\operatorname{rank}(A)\leq\min(n-1,p)$.

## 4. SVD e Análise de Componentes Principais

**Função:** `comparar(foto, pasta)`.

A decomposição em valores singulares da matriz centralizada produz:

$$A=U\Sigma V^T.$$

As colunas de $U$ e $V$ são ortonormais; $\Sigma$ contém os valores singulares $\sigma_1\geq\sigma_2\geq\cdots\geq0$. Na SVD reduzida, $m=\min(n,p)$, $U\in\mathbb R^{n\times m}$, $\Sigma\in\mathbb R^{m\times m}$ e $V^T\in\mathbb R^{m\times p}$.

Teoricamente, a matriz de covariância amostral é

$$C=\frac{A^T A}{n-1}=V\frac{\Sigma^2}{n-1}V^T.$$

Portanto, as colunas de $V$ constituem direções principais e os respectivos autovalores são $\lambda_j=\sigma_j^2/(n-1)$. O código calcula a SVD diretamente, sem construir a matriz de covariância de $4096\times4096$ elementos.

```python
_, s, Vt = np.linalg.svd(X_centralizada, full_matrices=False)
posto = np.count_nonzero(s > s[0] * 1e-6)
k = min(5, len(X) - 1, posto)
componentes = Vt[:k]
```

O posto numérico $r$ considera os valores singulares superiores a $10^{-6}\sigma_1$. A quantidade de componentes é $k=\min(5,n-1,r)$. O limite de cinco é uma decisão didática. A matriz `componentes` armazena $V_k^T\in\mathbb R^{k\times p}$. Quando $k=0$, não há variação útil e a comparação é interrompida.

## 5. Projeção e produto interno

**Função:** `comparar(foto, pasta)`.

As referências e a consulta são projetadas no mesmo subespaço, utilizando a média das referências e a matriz $V_k\in\mathbb R^{p\times k}$:

$$Z=A V_k\in\mathbb R^{n\times k},\qquad z=(x-\mu)V_k\in\mathbb R^{1\times k}.$$

Cada coordenada projetada resulta do produto interno entre o vetor centralizado e uma direção principal:

$$z_j=\langle x-\mu,v_j\rangle=\sum_{\ell=1}^{p}(x_\ell-\mu_\ell)v_{\ell j}.$$

```python
treino = X_centralizada @ componentes.T
teste = (consulta - media) @ componentes.T
```

O operador `@` realiza as multiplicações matriciais. A redução de dimensionalidade representa cada face por até cinco coordenadas em vez dos 4096 pixels iniciais.

## 6. Distância euclidiana e vizinho mais próximo

**Função:** `comparar(foto, pasta)`.

Para cada referência projetada $Z_i$, calcula-se a norma euclidiana da diferença em relação à consulta $z$:

$$d_i=\lVert Z_i-z\rVert_2=\sqrt{\sum_{j=1}^{k}(Z_{ij}-z_j)^2},\qquad i^*=\operatorname*{arg\,min}_{1\leq i\leq n}d_i.$$

```python
distancias = np.linalg.norm(treino - teste, axis=1)
i = int(np.argmin(distancias))
```

O índice $i^*$ seleciona a referência cuja distância é mínima; o rótulo corresponde ao nome de sua pasta. O algoritmo compara fotografias individualmente, sem calcular um centroide por participante. Não implementa um limiar de rejeição por distância: sempre retorna o vizinho mais próximo para uma consulta válida, inclusive se a pessoa estiver ausente do cadastro.

## 7. Variância explicada acumulada

**Função:** `comparar(foto, pasta)`.

A proporção de variância representada por $k$ componentes é dada por

$$\eta_k=\frac{\sum_{j=1}^{k}\lambda_j}{\sum_{j=1}^{m}\lambda_j}=\frac{\sum_{j=1}^{k}\sigma_j^2}{\sum_{j=1}^{m}\sigma_j^2},\qquad \text{porcentagem}=100\eta_k.$$

```python
variancia = float(np.sum(s[:k]**2) / np.sum(s**2))
return caminhos[i], float(distancias[i]), k, variancia
```

O fator $1/(n-1)$ da covariância cancela no quociente. O valor exibido representa a variância das referências, não a acurácia. Com seis referências centralizadas, o posto é no máximo cinco; por isso, conservar cinco componentes pode representar 100% da variância observada no treino.

## 8. Relação com as demais funções

### Comparação direta de um par

A função `comparar_duas(foto1, foto2)` utiliza dois vetores como linhas de $X$, centraliza a matriz e aplica SVD. A matriz centralizada de duas observações tem posto máximo 1. O código projeta ambas na primeira direção singular e calcula $d=\lVert Z_1-Z_2\rVert_2$. Se os vetores são idênticos, retorna distância zero e nenhum componente. Para dois vetores distintos, a distância no subespaço ajustado ao próprio par equivale, salvo arredondamento numérico, à distância euclidiana original. Este modo caracteriza a similaridade do par; não fornece classificação por identidade nem constitui avaliação de um modelo ajustado em referências independentes.

| Arquivo / função | Responsabilidade |
|---|---|
| `reconhecimento.py / abrir_foto` | Lê a fotografia, corrige a orientação EXIF e converte para RGB. |
| `reconhecimento.py / vetorizar` | Detecta o rosto e produz o vetor normalizado (seção 2). |
| `reconhecimento.py / comparar` | Constrói a matriz, centraliza, aplica SVD, projeta, calcula distâncias e variância (seções 3–7). |
| `reconhecimento.py / comparar_duas` | Calcula a distância entre duas fotos em um PCA ajustado ao par. |
| `main.py / nome_participante` | Solicita e valida o rótulo cadastrado. |
| `main.py / salvar` | Valida a imagem por meio de `vetorizar` e grava a referência em JPEG. |
| `main.py / listar_fotos` | Lista os arquivos de referência de um participante por data de modificação. |
| `main.py / resumo_cadastros` | Calcula a quantidade de referências existentes por participante. |
| `main.py / mostrar_cadastro` | Exibe as duas referências mais recentes e a quantidade total, sem modificar as imagens anteriores. |
| `main.py / cadastrar_arquivos` | Seleciona arquivos de referência e chama `salvar`. |
| `main.py / cadastrar_camera` | Captura uma foto e chama `salvar`. |
| `main.py / comparar_arquivo` | Seleciona a consulta e chama `mostrar_resultado`. |
| `main.py / comparar_duas_fotos` | Seleciona duas imagens em sequência, calcula a distância e exibe as fotos lado a lado. |
| `main.py / comparar_camera` | Captura a consulta e chama `mostrar_resultado`. |
| `main.py / mostrar_resultado` | Chama `comparar` e apresenta referência, distância, componentes e variância. |
| `main.py / exibir` | Redimensiona uma cópia para visualização, sem alterar os cálculos. |
| `main.py / executar` | Trata erros de entrada e apresenta mensagens. |
| `main.py / main` | Constrói a interface e associa os botões às operações. |
| `camera.py / capturar` | Captura quadros da webcam, converte BGR para RGB e devolve a foto selecionada. |

## 9. Validação experimental

O ensaio utiliza seis referências e três consultas frontais da CMU Face Images. Altera-se separadamente iluminação, escala e rotação no plano das consultas, mantendo as referências fixas. Obtêm-se 13 acertos, três erros de comparação e cinco recusas de detecção em 21 consultas, incluindo as três originais. O resultado caracteriza uma amostra pequena que reutiliza as mesmas fotos; não estima o desempenho geral. Consulte o [PDF](relatorio_progresso.pdf) para a tabela e análise.

## Referências

- TURK, M.; PENTLAND, A. Eigenfaces for recognition. *Journal of Cognitive Neuroscience*, v. 3, n. 1, p. 71–86, 1991. DOI: [10.1162/jocn.1991.3.1.71](https://doi.org/10.1162/jocn.1991.3.1.71).
- NUMPY. *numpy.linalg.svd: Singular Value Decomposition*. [Documentação técnica](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html).
- MITCHELL, T. *CMU Face Images* [conjunto de dados]. UCI Machine Learning Repository, 1997. DOI: [10.24432/C5JC79](https://doi.org/10.24432/C5JC79). Licença CC BY 4.0.

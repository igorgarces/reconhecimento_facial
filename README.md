# Reconhecimento facial com PCA

Experimento didático de Álgebra Linear que representa fotografias faciais como vetores, reduz sua dimensionalidade pela Análise de Componentes Principais (PCA) e compara as representações pela distância euclidiana. A aplicação recebe fotos de arquivos ou da webcam e utiliza o mesmo procedimento matemático nos dois cenários.

## 1. Requisitos

- Windows, Python 3.14 (versão utilizada na validação: 3.14.6) e Git. Instalação: [Python](https://www.python.org/downloads/) e [Git](https://git-scm.com/).
- Internet para instalar as dependências na primeira execução.
- Webcam para o segundo cenário.
- Fotografias autorizadas. Para comparar diretamente, bastam duas imagens. Para comparar com o cadastro, são necessárias pelo menos duas referências, que podem pertencer à mesma pessoa, e uma imagem distinta para teste. Para distinguir participantes, recomenda-se cadastrar duas ou três referências de cada pessoa.

## 2. Instalação após clonar o GitHub

1. Abra o PowerShell na pasta onde deseja salvar o projeto.
2. Clone o repositório, substituindo `USUARIO` pelo proprietário:

   ```powershell
   git clone https://github.com/USUARIO/reconhecimento_facial.git
   cd reconhecimento_facial
   ```

   Caso seja privado, utilize uma conta com acesso. Como alternativa, baixe o ZIP pelo botão **Code**, extraia-o e abra o terminal dentro da pasta extraída.

3. Confirme a versão do Python:

   ```powershell
   py -3.14 --version
   ```

4. Crie o ambiente virtual:

   ```powershell
   py -3.14 -m venv .venv
   ```

5. Instale as bibliotecas externas:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

6. Execute a aplicação:

   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```

   A interface apresenta opções de cadastro e comparação por arquivo ou câmera. Nas próximas execuções, repita apenas o passo 6; a ativação do ambiente virtual é desnecessária ao utilizar diretamente seu executável.

## 3. Cenário 1: fotos salvas

### Comparação direta entre duas fotos

Clique em **Comparar duas fotos**. Selecione a primeira foto e, no seletor seguinte, a segunda. A interface apresenta as duas imagens e a distância calculada em um PCA ajustado especificamente ao par. Essa modalidade independe do cadastro e mede semelhança entre representações, sem identificar a pessoa.

### Comparação com referências cadastradas

1. Na seção **Fotos do computador**, clique em **Cadastrar foto**.
2. Informe o nome ou apelido do participante e selecione duas ou três fotos frontais. Utilize Ctrl para selecionar vários arquivos.
3. Cadastre pelo menos duas referências, inclusive da mesma pessoa. As referências são armazenadas localmente em `fotos/<apelido>/`. Para distinguir entre participantes, cadastre mais de uma pessoa.
4. Clique em **Comparar com cadastro** e selecione uma imagem diferente das referências.
5. Observe a consulta, a referência mais próxima, a distância, o número de componentes e a variância representada.

Para adicionar novas referências à mesma pessoa, repita o cadastro com o mesmo apelido. Cada arquivo recebe um nome exclusivo; a interface apresenta as duas referências mais recentes, o total acumulado e a quantidade de fotos recusadas. O resumo de cadastro permanece visível durante a comparação.

Os arquivos pessoais não são fornecidos pelo repositório. Para reproduzir o ensaio documentado, consulte a base [CMU Face Images](https://archive.ics.uci.edu/dataset/124/cmu+face+images), sob licença CC BY 4.0. Utilize as versões integrais de 128 × 120 pixels, poses frontais e olhos abertos. Para cada participante, reserve a expressão triste para consulta e utilize as expressões neutra e feliz como referências.

## 4. Cenário 2: webcam

1. Na seção **Câmera ao vivo**, clique em **Cadastrar foto** e informe o apelido do participante.
2. Posicione um único rosto de frente, com iluminação adequada. Na prévia, pressione Espaço para capturar ou Esc para cancelar.
3. Repita o processo até obter ao menos duas referências. Para distinguir participantes, cadastre mais de uma pessoa.
4. Clique em **Comparar com cadastro** e capture outra imagem com Espaço.
5. Analise o resultado na janela principal.

As duas modalidades compartilham a pasta de referências. O PCA é recalculado a cada comparação, a partir das fotografias cadastradas. Para um experimento independente, mova as referências antigas para outra pasta local antes de iniciar o novo cadastro.

## 5. Interpretação e resolução de problemas

- **Distância:** quantifica a semelhança no espaço PCA. Quanto menor, mais próximas são as representações.
- **Componentes:** quantidade de direções principais, limitada a cinco e ao posto numérico da matriz centralizada.
- **Variância representada:** proporção da variância das referências retida pelo PCA. Não equivale à taxa de acerto.
- **Foto recusada:** utilize apenas um rosto, frontal, bem iluminado e suficientemente grande.
- **Câmera indisponível:** verifique a conexão, as permissões do Windows para aplicativos de área de trabalho e se outro programa está utilizando a webcam.
- **Erro de biblioteca:** confirme que está na pasta do projeto e repita a instalação do passo 5 da seção 2.

O método retorna a referência mais próxima sempre que a comparação é válida, inclusive quando a pessoa não consta no cadastro. Não há limiar de rejeição por distância.

## 6. Estrutura e bibliotecas

| Arquivo | Função |
|---|---|
| `main.py` | Interface, cadastro, seleção de imagens e apresentação dos resultados. |
| `reconhecimento.py` | Pré-processamento, vetorização, centralização, SVD, projeção PCA e distâncias. |
| `camera.py` | Prévia e captura de fotografias pela webcam. |
| `fotos/` | Referências locais por participante. |
| `requirements.txt` | Dependências externas e respectivas versões. |
| `FUNDAMENTOS.md` | Equações matemáticas e correspondência com o código. |
| `relatorio_progresso.pdf` | Registro do desenvolvimento, experimentos e roteiro. |

- **NumPy:** organiza vetores e matrizes, calcula a SVD e as distâncias.
- **OpenCV:** localiza rostos, redimensiona imagens e acessa a câmera.
- **Pillow:** abre, converte, salva e exibe fotografias.
- **Tkinter:** cria a interface e os seletores de arquivos; integra a biblioteca padrão do Python.
- **pathlib e uuid:** organizam caminhos e geram nomes únicos para os arquivos.

## 7. Fundamentação e resultados

O [documento científico](FUNDAMENTOS.md) apresenta as equações, as dimensões das matrizes e os trechos de código correspondentes. O [relatório de progresso](relatorio_progresso.pdf) reúne os experimentos de iluminação, escala e orientação (21 consultas) e a explicação matemática. As consultas originais produzem três acertos; considerando todas as condições, obtêm-se 13 acertos, três erros e cinco recusas. A webcam fornece quadros de 640 × 480 pixels na validação de hardware; a comparação ao vivo depende de novas capturas.

Na validação do cadastro local, são realizadas quatro comparações por exclusão individual, com três referências e uma consulta por rodada. Todas são concluídas sem erros de execução. Como o conjunto pertence a um único participante, o ensaio confirma o funcionamento da comparação, sem avaliar a distinção de identidades.

## 8. Publicação no GitHub

Crie um repositório vazio no GitHub, preferencialmente privado durante o desenvolvimento. Na pasta do projeto, execute uma única vez, caso ainda não seja um repositório Git:

```powershell
git init -b main
git add main.py reconhecimento.py camera.py requirements.txt README.md FUNDAMENTOS.md relatorio_progresso.pdf .gitignore .gitattributes fotos/.gitkeep
git status --short
git diff --cached --stat
git commit -m "Versão inicial do reconhecimento facial com PCA"
git remote add origin https://github.com/USUARIO/reconhecimento_facial.git
git push -u origin main
```

Substitua `USUARIO` pelo proprietário do repositório. Se o Git solicitar a identidade do autor do commit, configure `git config user.name` e `git config user.email` com os seus dados. Confira os arquivos listados antes do commit. O `.gitignore` exclui fotografias cadastradas, ambiente virtual e cache; somente o marcador `fotos/.gitkeep` representa a pasta vazia.

No GitHub, conceda acesso ao integrante nas configurações de colaboradores do repositório. Ele pode clonar o projeto conforme a seção 2. Não publique fotografias pessoais ou referências cadastradas.

## 9. Roteiro de 15 minutos

- 3 min: representação de imagens como matrizes e vetores.
- 4 min: centralização, SVD e PCA.
- 2 min: projeção e distância euclidiana.
- 4 min: demonstração de fotos salvas e webcam.
- 2 min: resultados e limitações.

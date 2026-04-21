# 📸 Cabine de Fotos Digital (Photo Booth)

Um software de cabine de fotos interativo e moderno feito em Python. Projetado para eventos, casamentos, formaturas ou festas, permitindo que os convidados tirem uma sequência de fotos que são automaticamente emolduradas em um template customizado e exportadas em alta qualidade para PDF.

## 🚀 Funcionalidades

- **Galeria de Templates:** Seleção visual rápida de temas previamente calibrados com exibição de miniaturas diretamente na tela inicial.
- **Captura Automática:** Contagem regressiva na tela e sequência de 6 fotos com intervalos automatizados e "flash" visual de resposta.
- **Processamento Dinâmico:** As fotos capturadas são ajustadas (crop) e inseridas *atrás* da imagem de template, respeitando recortes e molduras arredondadas perfeitamente.
- **Exportação Ágil:** Gera automaticamente um arquivo `.pdf` pronto para impressão ou compartilhamento ao fim de cada sessão.
- **Ferramenta de Calibração Integrada:** Inclui um script auxiliar (`calibrador.py`) para mapear de forma fácil as coordenadas e tamanhos dos buracos de novos templates com o clique do mouse.

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3.x
- **Interface Gráfica:** `Tkinter` (Nativo) - Projetado para operar em tela cheia (Fullscreen) nos totens.
- **Manipulação de Câmera:** `OpenCV` (`opencv-python`)
- **Processamento e Geração do PDF:** `Pillow` (PIL)

---

## 💻 Como Rodar o Projeto

### Pré-requisitos
1. Python 3.8+ instalado.
2. Uma Webcam conectada.
3. Instalar as dependências:
   ```bash
   pip install -r requirements.txt
   ```

### Iniciando a Cabine
Para abrir o sistema principal e começar a tirar fotos:
```bash
python main.py
```
O sistema abrirá em tela maximizada. Clique em **Galeria de Templates**, selecione o tema de sua preferência e pronto!

---

## 🎨 Adicionando e Calibrando Novos Templates

Não importa a resolução do seu template de fundo, o sistema se adapta. Siga os passos para adicionar um novo modelo:

1. Feche o sistema principal.
2. Execute o assistente de calibração:
   ```bash
   python calibrador.py
   ```
3. O sistema solicitará que você selecione a sua imagem de template (ex: `meu_casamento.png`). O ideal é que os espaços para as fotos na sua imagem sejam **transparentes**.
4. Siga as instruções em tela:
   - Clique no canto **superior esquerdo** do primeiro espaço vazio.
   - Clique no canto **inferior direito** do mesmo espaço.
   - Faça isso para todos os 6 espaços de fotos.
   - *(Cometeu um erro? Aperte `R` para recomeçar).*
5. Pressione `S` para Salvar e dê um nome ao tema (ex: `casamento_2026`).
6. Pronto! O sistema já copiou sua imagem e criou um arquivo `config.json` na pasta `templates/casamento_2026/`. O tema já estará na galeria do `main.py`.

---

## 📂 Estrutura de Diretórios

```
📁 projeto_cabine_foto/
├── main.py                # Sistema e UI Principal
├── camera_module.py       # Interação e timer do OpenCV
├── image_processor.py     # Colagem das fotos e conversão para PDF
├── calibrador.py          # Utilitário para adicionar novos fundos
├── requirements.txt
├── 📁 output/             # Os PDFs das fotos tiradas ficarão aqui!
└── 📁 templates/          # Banco de dados de Temas
    ├── 📁 natal_01/
    │   ├── config.json
    │   └── image.png
    └── 📁 casamento_xyz/
        ├── config.json
        └── image.png
```

---

*Desenvolvido com Python para momentos inesquecíveis.* 🎉

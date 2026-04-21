import cv2
import os
import json
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

pontos_atuais = []
retangulos = []

def desenhar_retangulo(event, x, y, flags, param):
    global pontos_atuais, retangulos
    
    img_copia = param[0].copy()

    if event == cv2.EVENT_LBUTTONDOWN:
        pontos_atuais.append((x, y))
        
        if len(pontos_atuais) == 2:
            x1, y1 = pontos_atuais[0]
            x2, y2 = pontos_atuais[1]
            
            top_left = (min(x1, x2), min(y1, y2))
            bottom_right = (max(x1, x2), max(y1, y2))
            
            w = bottom_right[0] - top_left[0]
            h = bottom_right[1] - top_left[1]
            
            retangulos.append((top_left[0], top_left[1], w, h))
            pontos_atuais = []
            print(f"Foto {len(retangulos)} mapeada.")

    for (rx, ry, rw, rh) in retangulos:
        cv2.rectangle(img_copia, (rx, ry), (rx+rw, ry+rh), (0, 255, 0), 2)
        
    if len(pontos_atuais) == 1:
        cv2.circle(img_copia, pontos_atuais[0], 3, (0, 0, 255), -1)
        cv2.rectangle(img_copia, pontos_atuais[0], (x, y), (255, 0, 0), 1)

    # Mostrar dicas na tela
    cv2.putText(img_copia, "s: Salvar | c/ESC: Cancelar | r: Reiniciar/Limpar tudo", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
    cv2.putText(img_copia, "s: Salvar | c/ESC: Cancelar | r: Reiniciar/Limpar tudo", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Calibrador de Template", img_copia)

def mostrar_tela_instrucoes(root):
    instrucoes = (
        "Bem-vindo ao Calibrador de Templates!\n\n"
        "Passo a Passo:\n"
        "1. Clique em 'OK' e selecione a imagem do seu template.\n"
        "2. Na tela que se abrir, clique no canto superior esquerdo do primeiro espaço da foto.\n"
        "3. Em seguida, clique no canto inferior direito do mesmo espaço para fechar o quadrado.\n"
        "4. Repita para todos os espaços.\n\n"
        "Comandos durante a calibração:\n"
        " - [ R ]: Aperte para limpar todas as marcações e recomeçar se errar.\n"
        " - [ S ]: Salvar as marcações e finalizar.\n"
        " - [ ESC ]: Cancelar tudo."
    )
    messagebox.showinfo("Instruções de Uso", instrucoes, parent=root)

def main():
    global retangulos, pontos_atuais
    
    root = tk.Tk()
    root.withdraw()
    
    mostrar_tela_instrucoes(root)
    
    caminho_img_original = filedialog.askopenfilename(
        title="Selecione a Imagem do Template",
        filetypes=[("Imagens", "*.png;*.jpg;*.jpeg")]
    )
    
    if not caminho_img_original:
        print("Operação cancelada na seleção da imagem.")
        return

    img = cv2.imread(caminho_img_original)
    if img is None:
        messagebox.showerror("Erro", "Não foi possível carregar a imagem.", parent=root)
        return

    cv2.namedWindow("Calibrador de Template", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Calibrador de Template", 800, 800)
    cv2.setMouseCallback("Calibrador de Template", desenhar_retangulo, param=[img])
    
    # Desenho inicial com o texto de dicas
    desenhar_retangulo(0, 0, 0, 0, param=[img])
    
    salvar = False
    
    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == 27 or key == ord('c'): # ESC ou c
            break
        elif key == ord('r'): # Reiniciar
            retangulos = []
            pontos_atuais = []
            print("\n*** Marcações limpas! Comece novamente. ***")
            desenhar_retangulo(0, 0, 0, 0, param=[img]) # Redesenha limpo
        elif key == ord('s'):
            if not retangulos:
                messagebox.showwarning("Aviso", "Nenhum espaço foi marcado! Faça as marcações ou cancele com ESC.", parent=root)
            else:
                salvar = True
                break
            
    cv2.destroyAllWindows()
    
    if salvar:
        nome_tema = simpledialog.askstring("Salvar Tema", "Digite um nome curto para este tema\n(ex: natal_2026, casamento_joao_maria):", parent=root)
        
        if not nome_tema:
            print("Salvamento cancelado pelo usuário.")
            return

        nome_tema = nome_tema.strip().replace(" ", "_").lower()
        
        # Estrutura de pastas: templates/nome_tema/
        pasta_destino = os.path.join(os.getcwd(), "templates", nome_tema)
        os.makedirs(pasta_destino, exist_ok=True)
        
        # Copiar imagem
        extensao = os.path.splitext(caminho_img_original)[1]
        nome_arquivo_img = f"image{extensao}"
        caminho_destino_img = os.path.join(pasta_destino, nome_arquivo_img)
        shutil.copy2(caminho_img_original, caminho_destino_img)
        
        # Salvar JSON
        med_w = int(sum(r[2] for r in retangulos) / len(retangulos))
        med_h = int(sum(r[3] for r in retangulos) / len(retangulos))
        posicoes = [[r[0], r[1]] for r in retangulos]
        
        # O caminho da imagem salvo no JSON será relativo à pasta templates (ou o basename)
        # Mais simples: salvar o nome do arquivo, já que o main lerá da própria pasta
        dados = {
            "template_image": nome_arquivo_img,
            "theme_name": nome_tema,
            "photo_width": med_w,
            "photo_height": med_h,
            "photo_positions": posicoes
        }
        
        caminho_json = os.path.join(pasta_destino, "config.json")
        with open(caminho_json, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=4)
            
        print(f"\nSucesso! Template e configurações salvos em:\n{pasta_destino}")
        messagebox.showinfo("Sucesso", f"Template '{nome_tema}' configurado e pronto para uso!", parent=root)
    else:
        print("Calibração finalizada sem salvar.")

if __name__ == "__main__":
    main()

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import time
import os

from camera_module import CameraController
from image_processor import ImageProcessor

class PhotoBoothApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cabine de Fotos")
        # Maximizar a janela para o tamanho da tela do SO
        self.root.state('zoomed')
        self.root.configure(bg="#222222")

        self.camera = None
        self.processor = ImageProcessor()
        
        # Estado do aplicativo: 'START', 'COUNTDOWN', 'CAPTURING', 'PROCESSING'
        self.state = 'START'
        self.photos_taken = []
        self.max_photos = 6
        self.config_dict = {}
        
        self.countdown_start_time = 0
        self.capture_interval_start = 0
        
        self.setup_ui()

    def setup_ui(self):
        # Limpar widgets existentes
        for widget in self.root.winfo_children():
            widget.destroy()

        if self.state == 'START':
            self.title_label = tk.Label(self.root, text="Memórias de Natal", font=("Helvetica", 36, "bold"), fg="white", bg="#222222")
            self.title_label.pack(pady=100)

            btn_frame = tk.Frame(self.root, bg="#222222")
            btn_frame.pack(pady=20)

            self.gallery_btn = tk.Button(btn_frame, text="Galeria de Templates", font=("Helvetica", 18), bg="#FF9800", fg="white", command=self.show_gallery)
            self.gallery_btn.pack(side=tk.LEFT, padx=10)

            self.start_btn = tk.Button(btn_frame, text="Iniciar Sessão Rápida", font=("Helvetica", 18), bg="#4CAF50", fg="white", command=self.start_session)
            self.start_btn.pack(side=tk.LEFT, padx=10)

        elif self.state == 'SELECT_TEMPLATE':
            self.title_label = tk.Label(self.root, text="Selecione um Tema", font=("Helvetica", 36, "bold"), fg="white", bg="#222222")
            self.title_label.pack(pady=40)
            
            # Criar um Frame com Canvas e Scrollbar para a galeria
            container = tk.Frame(self.root, bg="#222222")
            container.pack(fill=tk.BOTH, expand=True, padx=50, pady=20)
            
            canvas = tk.Canvas(container, bg="#222222", highlightthickness=0)
            scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg="#222222")
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            self.populate_gallery(scrollable_frame)
            
            self.back_btn = tk.Button(self.root, text="Voltar", font=("Helvetica", 18), bg="#F44336", fg="white", command=self.reset_app)
            self.back_btn.pack(pady=20)

        elif self.state in ['COUNTDOWN', 'CAPTURING']:
            self.video_label = tk.Label(self.root, bg="black")
            self.video_label.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
            
            self.info_label = tk.Label(self.root, text="", font=("Helvetica", 24, "bold"), fg="white", bg="#222222")
            self.info_label.pack(pady=10)
            
            self.update_video_loop()

        elif self.state == 'PROCESSING':
            self.title_label = tk.Label(self.root, text="Processando suas fotos...", font=("Helvetica", 36, "bold"), fg="white", bg="#222222")
            self.title_label.pack(pady=200)

        elif self.state == 'DONE':
            self.title_label = tk.Label(self.root, text="Tudo Pronto!", font=("Helvetica", 36, "bold"), fg="white", bg="#222222")
            self.title_label.pack(pady=100)
            
            self.msg_label = tk.Label(self.root, text="O seu PDF foi gerado na pasta 'output'.", font=("Helvetica", 20), fg="white", bg="#222222")
            self.msg_label.pack(pady=20)

            btn_frame = tk.Frame(self.root, bg="#222222")
            btn_frame.pack(pady=50)

            if hasattr(self, 'last_pdf_path') and self.last_pdf_path:
                self.open_pdf_btn = tk.Button(btn_frame, text="Abrir PDF Gerado", font=("Helvetica", 24), bg="#FF5722", fg="white", command=self.open_last_pdf)
                self.open_pdf_btn.pack(side=tk.LEFT, padx=10)

            self.restart_btn = tk.Button(btn_frame, text="Tirar Mais Fotos", font=("Helvetica", 24), bg="#2196F3", fg="white", command=self.reset_app)
            self.restart_btn.pack(side=tk.LEFT, padx=10)

    def open_last_pdf(self):
        if hasattr(self, 'last_pdf_path') and os.path.exists(self.last_pdf_path):
            try:
                # O os.startfile é específico do Windows e perfeito para abrir PDFs com o leitor padrão
                os.startfile(self.last_pdf_path)
            except AttributeError:
                import subprocess
                subprocess.call(['open', self.last_pdf_path]) # Para macOS fallback

    def show_gallery(self):
        self.state = 'SELECT_TEMPLATE'
        self.setup_ui()

    def populate_gallery(self, parent_frame):
        import glob
        import json
        
        templates_dir = os.path.join(os.getcwd(), "templates")
        if not os.path.exists(templates_dir):
            tk.Label(parent_frame, text="Nenhum template encontrado. Use o Calibrador primeiro.", bg="#222222", fg="white", font=("Helvetica", 16)).pack()
            return
            
        # Buscar todos os arquivos config.json dentro das subpastas
        config_files = glob.glob(os.path.join(templates_dir, "*", "config.json"))
        
        if not config_files:
            tk.Label(parent_frame, text="Nenhuma pasta de template configurada encontrada.", bg="#222222", fg="white", font=("Helvetica", 16)).pack()
            return

        row = 0
        col = 0
        max_cols = 4 # Número de miniaturas por linha
        
        self.thumbnails = [] # Manter a referência das imagens em memória para o Tkinter não apagar
        
        for config_path in config_files:
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                theme_name = config.get("theme_name", "Desconhecido")
                img_name = config.get("template_image")
                
                if not img_name:
                    continue
                    
                img_path = os.path.join(os.path.dirname(config_path), img_name)
                
                # Ler a imagem e criar a miniatura
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    img.thumbnail((200, 250))
                    img_tk = ImageTk.PhotoImage(img)
                    self.thumbnails.append(img_tk)
                    
                    # Criar um card (Frame) para o template
                    card = tk.Frame(parent_frame, bg="#333333", padx=10, pady=10)
                    card.grid(row=row, column=col, padx=15, pady=15)
                    
                    img_label = tk.Label(card, image=img_tk, bg="#333333", cursor="hand2")
                    img_label.pack()
                    
                    name_label = tk.Label(card, text=theme_name.upper(), font=("Helvetica", 14, "bold"), bg="#333333", fg="white")
                    name_label.pack(pady=5)
                    
                    # Quando clicar na imagem ou no texto, seleciona o template
                    select_cmd = lambda p=config_path, d=config_path: self.select_template_from_gallery(p)
                    img_label.bind("<Button-1>", lambda e, cmd=select_cmd: cmd())
                    name_label.bind("<Button-1>", lambda e, cmd=select_cmd: cmd())
                    
                    col += 1
                    if col >= max_cols:
                        col = 0
                        row += 1
                        
            except Exception as e:
                print(f"Erro ao carregar {config_path}: {e}")

    def select_template_from_gallery(self, config_path):
        import json
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config_dict = json.load(f)
                
            # O image_processor precisa saber o caminho exato da imagem.
            # Vamos embutir o caminho absoluto no config_dict para facilitar a vida do processador.
            img_name = self.config_dict.get("template_image")
            if img_name:
                self.config_dict["template_path"] = os.path.join(os.path.dirname(config_path), img_name)
            
            self.start_session()
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar a configuração: {e}")

    def start_session(self):
        if not self.config_dict:
            # Tenta carregar um arquivo padrão ou avisa o usuário
            messagebox.showwarning("Aviso", "Nenhum template carregado! Por favor, carregue um arquivo .json antes de iniciar.")
            return

        try:
            self.camera = CameraController()
        except Exception as e:
            messagebox.showerror("Erro de Câmera", str(e))
            return

        self.photos_taken = []
        self.state = 'COUNTDOWN'
        self.countdown_start_time = time.time()
        self.setup_ui()

    def update_video_loop(self):
        if self.state not in ['COUNTDOWN', 'CAPTURING']:
            return

        frame_rgb = self.camera.get_frame()
        
        if frame_rgb is not None:
            # Lógica de estados
            current_time = time.time()
            
            if self.state == 'COUNTDOWN':
                elapsed = current_time - self.countdown_start_time
                remaining = 5 - int(elapsed)
                
                if remaining > 0:
                    self.info_label.config(text=f"Prepare-se! Começando em {remaining}...")
                else:
                    self.state = 'CAPTURING'
                    self.capture_interval_start = time.time() - 2  # Para tirar a 1a foto imediatamente
            
            elif self.state == 'CAPTURING':
                elapsed_since_last_photo = current_time - self.capture_interval_start
                
                # Feedback de fotos restantes
                remaining_photos = self.max_photos - len(self.photos_taken)
                self.info_label.config(text=f"Sorria! Fotos restantes: {remaining_photos}")
                
                if elapsed_since_last_photo >= 2.0:
                    # Tira a foto
                    img_pil = Image.fromarray(frame_rgb)
                    self.photos_taken.append(img_pil)
                    self.capture_interval_start = current_time
                    
                    # Efeito de flash (piscar a tela) - simplificado
                    self.root.configure(bg="white")
                    self.root.after(100, lambda: self.root.configure(bg="#222222"))
                    
                    if len(self.photos_taken) >= self.max_photos:
                        self.finish_capture()
                        return

            # Converter para exibir no Tkinter
            # Redimensionar para caber na tela
            img = Image.fromarray(frame_rgb)
            img.thumbnail((800, 600))
            img_tk = ImageTk.PhotoImage(image=img)
            
            self.video_label.imgtk = img_tk
            self.video_label.configure(image=img_tk)

        # Chama a si mesmo em 30ms (aprox 30fps)
        self.root.after(30, self.update_video_loop)

    def finish_capture(self):
        self.camera.release()
        self.state = 'PROCESSING'
        self.setup_ui()
        
        # Iniciar processamento numa thread separada ou apenas dar um pequeno delay para a UI atualizar
        self.root.after(500, self.process_photos)

    def process_photos(self):
        # Garantir que a pasta de templates exista
        if not os.path.exists("templates"):
            os.makedirs("templates")
        if not os.path.exists("output"):
            os.makedirs("output")
            
        template_path = "templates/template.png"
        
        # Se não houver template, criar um branco para teste
        if not os.path.exists(template_path):
            print("Template não encontrado. Criando um template em branco para testes.")
            # Um A4 a 150dpi (aprox 1240 x 1754)
            blank = Image.new("RGB", (1240, 1754), "white")
            blank.save(template_path)
            
        timestamp = int(time.time())
        output_path = f"output/sessao_{timestamp}.pdf"
        self.last_pdf_path = os.path.abspath(output_path)
        
        success = self.processor.process_and_save(self.photos_taken, self.config_dict, output_path)
        
        if success:
            self.state = 'DONE'
            self.setup_ui()
        else:
            messagebox.showerror("Erro", "Não foi possível gerar o PDF.")
            self.reset_app()

    def reset_app(self):
        self.state = 'START'
        self.setup_ui()

if __name__ == "__main__":
    root = tk.Tk()
    app = PhotoBoothApp(root)
    root.mainloop()

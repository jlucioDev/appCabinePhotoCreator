import os
from PIL import Image, ImageOps
from fpdf import FPDF

class ImageProcessor:
    def __init__(self):
        # Configuração aproximada das coordenadas para as 6 fotos no template de exemplo.
        # Estas coordenadas (x, y) e o tamanho (largura, altura) precisarão ser ajustadas
        # de acordo com o tamanho real da imagem de template que o usuário for usar.
        # Assumindo um layout de 2 linhas x 3 colunas para as fotos.
        
        # Vamos supor um tamanho de template padrão, e as posições relativas.
        # Estes são valores de placeholder (Largura_foto, Altura_foto)
        # A configuração padrão será mantida como fallback, mas o ideal é passar
        # o dicionário lido do arquivo JSON nas chamadas.
        self.photo_width = 300
        self.photo_height = 300
        self.photo_positions = []

    def process_and_save(self, photos, config_dict, output_pdf_path):
        """
        Processa as fotos tiradas, posiciona no template e salva como PDF.
        :param photos: Lista de imagens PIL.
        :param config_dict: Dicionário contendo os caminhos e coordenadas do template.
        :param output_pdf_path: Caminho de destino para salvar o arquivo final.
        """
        try:
            template_path = config_dict.get("template_path", "templates/template.jpg")
            photo_w = config_dict.get("photo_width", self.photo_width)
            photo_h = config_dict.get("photo_height", self.photo_height)
            positions = config_dict.get("photo_positions", self.photo_positions)

            # Carregar o template de fundo
            template = Image.open(template_path).convert("RGBA")
            
            # Ajustar coordenadas se o template tiver tamanho diferente (simplificação)
            # Idealmente, o tamanho das fotos e posições seria proporcional ao tamanho real do template.
            
            if len(photos) != 6:
                print("Aviso: Número de fotos diferente de 6.")
                
            for i, photo in enumerate(photos):
                if i >= len(positions):
                    break # Ignorar fotos extras se houver
                
                pos_x, pos_y = positions[i]
                
                # Redimensionar e cortar a foto para caber no espaço perfeitamente
                # Usamos ImageOps.fit para preencher o espaço sem distorcer (crop central)
                photo_resized = ImageOps.fit(photo, (photo_w, photo_h), method=Image.Resampling.LANCZOS)
                
                # Colar a foto no template
                template.paste(photo_resized, (pos_x, pos_y))

            # Salvar como PDF
            # Primeiro salvamos temporariamente como JPG (ou PNG) de alta qualidade
            # O fpdf é ótimo para colocar a imagem numa página PDF
            
            # Converter para RGB para salvar como JPG/PDF (PDF não suporta RGBA da mesma forma)
            final_image = template.convert("RGB")
            
            # Salvar usando apenas o PIL (Pillow suporta salvar diretamente como PDF!)
            final_image.save(output_pdf_path, "PDF", resolution=100.0, save_all=True)
            
            print(f"Sucesso: PDF salvo em {output_pdf_path}")
            return True
            
        except Exception as e:
            print(f"Erro ao processar imagens: {e}")
            return False

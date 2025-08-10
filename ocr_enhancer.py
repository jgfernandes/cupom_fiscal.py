import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageTk, ImageEnhance
import os
import tempfile
from datetime import datetime
import threading
import tkinter.messagebox

class OCREnhancer:
    def __init__(self, root):
        self.root = root
        self.root.title("Enhancer OCR de Cupom Fiscal")
        self.root.geometry("1200x800")
        
        # Configuração do Tesseract (ajuste para o caminho do seu Tesseract)
        # Para Windows, descomente a linha abaixo e ajuste o caminho
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Verificar Tesseract
        self.tesseract_available = self.check_tesseract()
        if not self.tesseract_available:
            messagebox = tk.messagebox.showwarning(
                "Tesseract não encontrado",
                "O Tesseract OCR não foi encontrado no sistema.\n\n"
                "1. Baixe e instale em: https://github.com/UB-Mannheim/tesseract/wiki\n"
                "2. Instale o pacote de idioma português\n"
                "3. Reinicie o programa\n\n"
                "Você ainda pode usar o programa para ajustar imagens, "
                "mas o OCR não funcionará."
            )
        
        # Variáveis
        self.image_path = None
        self.original_image = None
        self.current_image = None
        self.processed_image = None
        self.preview_image = None
        self.ocr_history = []  # Lista para armazenar tentativas de OCR
        self.selected_version = None
        self.preview_window = None
        self.processing_lock = threading.Lock()
        self.is_processing = False
        
        # Variáveis de desempenho
        self.preview_max_width = 800
        self.preview_max_height = 600
        self.low_quality_preview = tk.BooleanVar(value=True)
        self.delayed_update = None
        self.update_delay = 300  # ms
        
        # Parâmetros de imagem
        self.brightness_val = tk.DoubleVar(value=1.0)
        self.contrast_val = tk.DoubleVar(value=1.0)
        self.threshold_val = tk.IntVar(value=127)
        self.gaussian_blur_val = tk.IntVar(value=0)
        self.sharpen_val = tk.DoubleVar(value=1.0)
        self.hue_val = tk.IntVar(value=0)  # Novo controle de HUE (0-180)
        
        # Parâmetros de zoom
        self.zoom_factor = 1.0
        self.max_zoom = 5.0
        self.min_zoom = 0.25  # Reduzido para permitir mais zoom out

        # Variáveis para navegação com o mouse
        self.panning = False
        self.pan_start_x = 0
        self.pan_start_y = 0
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame esquerdo para controles
        left_frame = ttk.LabelFrame(main_frame, text="Controles")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=5, pady=5)
        
        # Frame para botões principais
        buttons_frame = ttk.Frame(left_frame)
        buttons_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(buttons_frame, text="Abrir Imagem", command=self.load_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Extrair Texto", command=self.process_ocr).pack(side=tk.LEFT, padx=5)
        self.apply_button = ttk.Button(buttons_frame, text="Aplicar Ajustes", command=self.apply_adjustments)
        self.apply_button.pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Restaurar Original", command=self.reset_image).pack(side=tk.LEFT, padx=5)
        
        # Botão para salvar imagem
        ttk.Button(buttons_frame, text="Salvar Como", command=self.save_image).pack(side=tk.LEFT, padx=5)
        
        # Frame de zoom
        zoom_frame = ttk.LabelFrame(left_frame, text="Zoom")
        zoom_frame.pack(fill=tk.X, padx=5, pady=5)
        
        zoom_buttons = ttk.Frame(zoom_frame)
        zoom_buttons.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(zoom_buttons, text="−", width=3, command=self.zoom_out).pack(side=tk.LEFT, padx=5)
        self.zoom_label = ttk.Label(zoom_buttons, text="100%")
        self.zoom_label.pack(side=tk.LEFT, padx=10)
        ttk.Button(zoom_buttons, text="+", width=3, command=self.zoom_in).pack(side=tk.LEFT, padx=5)
        ttk.Button(zoom_buttons, text="Ajustar", command=self.zoom_fit).pack(side=tk.LEFT, padx=10)
        
        # Slider de zoom
        self.zoom_slider = ttk.Scale(zoom_frame, from_=25, to=500, 
                                    orient="horizontal", command=self.on_zoom_slider_change)
        self.zoom_slider.set(100)
        self.zoom_slider.pack(fill=tk.X, padx=5, pady=(0, 5))
        
        # Opções de desempenho
        perf_frame = ttk.LabelFrame(left_frame, text="Desempenho")
        perf_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Checkbutton(perf_frame, text="Preview em baixa qualidade", 
                        variable=self.low_quality_preview).pack(anchor=tk.W, padx=5, pady=5)
        
        # Controles de ajuste - BARRAS MAIORES
        controls_frame = ttk.LabelFrame(left_frame, text="Ajustes Manuais")
        controls_frame.pack(fill=tk.X, padx=5, pady=10)
        
        # Brilho
        ttk.Label(controls_frame, text="Brilho:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Scale(controls_frame, from_=0.1, to=3.0, variable=self.brightness_val, length=200, 
                  command=lambda x: self.schedule_update()).grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        self.brightness_label = ttk.Label(controls_frame, text="1.00", width=5)
        self.brightness_label.grid(row=0, column=2, padx=5)
        
        # Contraste
        ttk.Label(controls_frame, text="Contraste:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Scale(controls_frame, from_=0.1, to=3.0, variable=self.contrast_val, length=200, 
                  command=lambda x: self.schedule_update()).grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
        self.contrast_label = ttk.Label(controls_frame, text="1.00", width=5)
        self.contrast_label.grid(row=1, column=2, padx=5)
        
        # Threshold
        ttk.Label(controls_frame, text="Threshold:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Scale(controls_frame, from_=0, to=255, variable=self.threshold_val, length=200, 
                  command=lambda x: self.schedule_update()).grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        self.threshold_label = ttk.Label(controls_frame, text="127", width=5)
        self.threshold_label.grid(row=2, column=2, padx=5)
        
        # Gaussian Blur
        ttk.Label(controls_frame, text="Gaussian Blur:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Scale(controls_frame, from_=0, to=10, variable=self.gaussian_blur_val, length=200, 
                  command=lambda x: self.schedule_update()).grid(row=3, column=1, sticky=tk.EW, padx=5, pady=5)
        self.gaussian_label = ttk.Label(controls_frame, text="0", width=5)
        self.gaussian_label.grid(row=3, column=2, padx=5)
        
        # Nitidez
        ttk.Label(controls_frame, text="Nitidez:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Scale(controls_frame, from_=0.1, to=5.0, variable=self.sharpen_val, length=200, 
                  command=lambda x: self.schedule_update()).grid(row=4, column=1, sticky=tk.EW, padx=5, pady=5)
        self.sharpen_label = ttk.Label(controls_frame, text="1.00", width=5)
        self.sharpen_label.grid(row=4, column=2, padx=5)
        
        # Hue (Matiz) - NOVO
        ttk.Label(controls_frame, text="Matiz:").grid(row=5, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Scale(controls_frame, from_=0, to=180, variable=self.hue_val, length=200, 
                  command=lambda x: self.schedule_update()).grid(row=5, column=1, sticky=tk.EW, padx=5, pady=5)
        self.hue_label = ttk.Label(controls_frame, text="0", width=5)
        self.hue_label.grid(row=5, column=2, padx=5)
        
        # Opções adicionais
        additional_frame = ttk.LabelFrame(left_frame, text="Opções Adicionais")
        additional_frame.pack(fill=tk.X, padx=5, pady=10)
        
        # Inverter imagem
        self.invert_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(additional_frame, text="Inverter Cores", variable=self.invert_var, 
                        command=self.schedule_update).pack(anchor=tk.W, padx=5, pady=5)
        
        # Converter para escala de cinza
        self.grayscale_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(additional_frame, text="Escala de Cinza", variable=self.grayscale_var, 
                        command=self.schedule_update).pack(anchor=tk.W, padx=5, pady=5)
        
        # Preto e branco (threshold binário)
        self.bw_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(additional_frame, text="Preto e Branco", variable=self.bw_var, 
                        command=self.schedule_update).pack(anchor=tk.W, padx=5, pady=5)
        
        # Deskew (correção de inclinação)
        self.deskew_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(additional_frame, text="Corrigir Inclinação", variable=self.deskew_var, 
                        command=self.schedule_update).pack(anchor=tk.W, padx=5, pady=5)
        
        # Remover ruído
        self.denoise_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(additional_frame, text="Remover Ruído", variable=self.denoise_var, 
                        command=self.schedule_update).pack(anchor=tk.W, padx=5, pady=5)
        
        # Frame central para imagem
        self.image_frame = ttk.LabelFrame(main_frame, text="Imagem")
        self.image_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Canvas para permitir rolagem da imagem
        self.canvas = tk.Canvas(self.image_frame, bd=0, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        h_scrollbar = ttk.Scrollbar(self.image_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        v_scrollbar = ttk.Scrollbar(self.image_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas.config(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        # Label para imagem dentro do canvas
        self.image_label = ttk.Label(self.canvas)
        self.canvas_window = self.canvas.create_window(0, 0, window=self.image_label, anchor=tk.NW)
        
        # Configurar eventos do mouse para zoom e navegação
        self.canvas.bind("<MouseWheel>", self.mouse_wheel_zoom)
        self.canvas.bind("<Button-4>", self.mouse_wheel_zoom)  # Linux scroll up
        self.canvas.bind("<Button-5>", self.mouse_wheel_zoom)  # Linux scroll down
        
        # Eventos para navegação com o mouse (pan)
        self.canvas.bind("<space>", self.start_pan_mode)
        self.canvas.bind("<KeyRelease-space>", self.stop_pan_mode)
        self.canvas.bind("<ButtonPress-1>", self.start_pan)
        self.canvas.bind("<B1-Motion>", self.pan_image)
        self.canvas.bind("<ButtonRelease-1>", self.stop_pan)
        
        # Frame direito para histórico e resultados
        right_frame = ttk.LabelFrame(main_frame, text="Histórico e Resultados")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=5, pady=5, ipadx=5, ipady=5)
        
        # Lista de versões
        ttk.Label(right_frame, text="Histórico de Versões:").pack(anchor=tk.W, padx=5, pady=5)
        
        self.history_frame = ttk.Frame(right_frame)
        self.history_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.version_listbox = tk.Listbox(self.history_frame, width=40, height=10)
        self.version_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.version_listbox.bind('<<ListboxSelect>>', self.on_version_select)
        
        scrollbar = ttk.Scrollbar(self.history_frame, orient="vertical", command=self.version_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.version_listbox.config(yscrollcommand=scrollbar.set)
        
        # Botões para gerenciar histórico
        history_buttons_frame = ttk.Frame(right_frame)
        history_buttons_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(history_buttons_frame, text="Mostrar Preview", command=self.show_preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(history_buttons_frame, text="Aplicar Versão", command=self.apply_selected_version).pack(side=tk.LEFT, padx=5)
        
        # Status bar
        status_frame = ttk.Frame(self.root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto")
        status_bar = ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, side=tk.LEFT, expand=True)
        
        # Indicador de status do Tesseract
        self.tesseract_status_frame = ttk.Frame(status_frame)
        self.tesseract_status_frame.pack(side=tk.RIGHT, padx=5)
        
        self.tesseract_label = ttk.Label(self.tesseract_status_frame, 
                                        text=f"OCR: {'Disponível ✓' if self.tesseract_available else 'Indisponível ✗'}")
        self.tesseract_label.pack(side=tk.RIGHT, padx=5)
        
        # Ajustar cores do status do OCR
        if self.tesseract_available:
            self.tesseract_label.configure(foreground="green")
        else:
            self.tesseract_label.configure(foreground="red")
        
        # Adicionar tooltip ao indicador de OCR
        self.tesseract_label.bind("<Enter>", self.show_tesseract_info)
        self.tesseract_label.bind("<Leave>", self.hide_tesseract_info)
        
        # Criar tooltip (será exibido ao passar o mouse)
        self.tesseract_tooltip = None
        
        # Configurar eventos para atualizar os labels dos valores
        self.brightness_val.trace_add("write", self.update_value_labels)
        self.contrast_val.trace_add("write", self.update_value_labels)
        self.threshold_val.trace_add("write", self.update_value_labels)
        self.gaussian_blur_val.trace_add("write", self.update_value_labels)
        self.sharpen_val.trace_add("write", self.update_value_labels)
        self.hue_val.trace_add("write", self.update_value_labels)
        
        # Adicionar botão para verificar ou instalar tesseract
        if not self.tesseract_available:
            install_frame = ttk.Frame(left_frame)
            install_frame.pack(fill=tk.X, padx=5, pady=5)
            
            ttk.Button(install_frame, text="Verificar Tesseract", 
                    command=self.check_tesseract_installation).pack(side=tk.LEFT, padx=5)
            ttk.Button(install_frame, text="Instruções", 
                    command=self.show_tesseract_instructions).pack(side=tk.LEFT, padx=5)
    
    def update_value_labels(self, *args):
        """Atualiza os labels com os valores atuais dos controles"""
        self.brightness_label.config(text=f"{self.brightness_val.get():.2f}")
        self.contrast_label.config(text=f"{self.contrast_val.get():.2f}")
        self.threshold_label.config(text=f"{int(self.threshold_val.get())}")
        self.gaussian_label.config(text=f"{int(self.gaussian_blur_val.get())}")
        self.sharpen_label.config(text=f"{self.sharpen_val.get():.2f}")
        self.hue_label.config(text=f"{int(self.hue_val.get())}")
    
    def schedule_update(self):
        """Agenda a atualização da imagem para evitar múltiplas chamadas sequenciais"""
        # Cancelar qualquer atualização pendente
        if self.delayed_update is not None:
            self.root.after_cancel(self.delayed_update)
        
        # Agendar nova atualização
        self.delayed_update = self.root.after(self.update_delay, self.update_preview)
    
    def load_image(self):
        """Carrega uma imagem para processamento"""
        file_path = filedialog.askopenfilename(
            title="Selecione uma imagem",
            filetypes=[("Imagens", "*.png;*.jpg;*.jpeg;*.bmp;*.tif;*.tiff")]
        )
        
        if file_path:
            self.image_path = file_path
            self.original_image = cv2.imread(self.image_path)
            self.current_image = self.original_image.copy()
            self.zoom_factor = 1.0
            self.status_var.set(f"Imagem carregada: {os.path.basename(file_path)}")
            
            # Verificar tamanho da imagem
            h, w = self.original_image.shape[:2]
            if h > 2000 or w > 2000:
                self.status_var.set(f"Imagem grande ({w}x{h}). Processamento pode ser lento.")
            
            # Limpar histórico
            self.ocr_history = []
            self.version_listbox.delete(0, tk.END)
            
            # Atualizar visualização
            self.update_preview()
    
    def apply_adjustments(self):
        """Aplica os ajustes em alta qualidade"""
        if self.original_image is None:
            return
        
        self.status_var.set("Aplicando ajustes em alta qualidade...")
        self.root.update_idletasks()
        
        # Desativar baixa qualidade temporariamente para processamento completo
        old_setting = self.low_quality_preview.get()
        self.low_quality_preview.set(False)
        
        # Processar em thread para não travar UI
        threading.Thread(target=self._apply_adjustments_thread, args=(old_setting,), daemon=True).start()
    
    def _apply_adjustments_thread(self, restore_setting):
        """Thread para aplicar ajustes em alta qualidade"""
        try:
            with self.processing_lock:
                self.is_processing = True
                self.update_preview()
                self.is_processing = False
                
            # Restaurar configuração anterior
            self.low_quality_preview.set(restore_setting)
            
            # Atualizar UI no thread principal
            self.root.after(0, lambda: self.status_var.set("Ajustes aplicados em alta qualidade"))
        except Exception as e:
            self.root.after(0, lambda: self.status_var.set(f"Erro ao aplicar ajustes: {str(e)}"))
    
    def _get_scaled_image(self, image, scale_factor=None):
        """Retorna uma versão redimensionada da imagem para preview"""
        if scale_factor is None and self.low_quality_preview.get():
            # Calcular fator de escala baseado no tamanho da imagem
            h, w = image.shape[:2]
            scale_w = self.preview_max_width / w if w > self.preview_max_width else 1.0
            scale_h = self.preview_max_height / h if h > self.preview_max_height else 1.0
            scale_factor = min(scale_w, scale_h)
            
            # Não aumentar imagens pequenas
            if scale_factor > 1.0:
                scale_factor = 1.0
        
        if scale_factor is not None and scale_factor != 1.0:
            new_width = int(image.shape[1] * scale_factor)
            new_height = int(image.shape[0] * scale_factor)
            return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_NEAREST)
        
        return image
    
    def update_preview(self):
        """Atualiza a visualização com os ajustes aplicados"""
        if self.original_image is None:
            return
        
        # Mostrar progresso
        self.status_var.set("Atualizando imagem...")
        self.root.update_idletasks()
        
        # Iniciar em uma thread separada
        threading.Thread(target=self._update_preview_thread, daemon=True).start()
    
    def _update_preview_thread(self):
        """Processa a atualização da imagem em uma thread separada"""
        try:
            with self.processing_lock:
                # Usar imagem original como base
                self.current_image = self.original_image.copy()
                
                # Se o usuário escolheu escala de cinza
                if self.grayscale_var.get() and len(self.current_image.shape) > 2:
                    self.current_image = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
                    # Converter para 3 canais para operações posteriores
                    self.current_image = cv2.cvtColor(self.current_image, cv2.COLOR_GRAY2BGR)
                
                # Aplicar alteração de matiz (HUE) - NOVO
                if self.hue_val.get() != 0 and len(self.current_image.shape) > 2:
                    # Converter para HSV
                    hsv = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2HSV)
                    # Ajustar o canal H (Hue)
                    h, s, v = cv2.split(hsv)
                    h = (h + self.hue_val.get()) % 180  # Aplicar deslocamento de matiz (0-180)
                    hsv = cv2.merge([h, s, v])
                    # Voltar para BGR
                    self.current_image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
                
                # Aplicar ajustes de brilho e contraste
                self.current_image = self.adjust_brightness_contrast(
                    self.current_image, 
                    self.brightness_val.get(), 
                    self.contrast_val.get()
                )
                
                # Aplicar ajuste de nitidez
                if self.sharpen_val.get() > 1.0:
                    self.current_image = self.sharpen_image(self.current_image, self.sharpen_val.get())
                
                # Converter para escala de cinza para operações de threshold
                if len(self.current_image.shape) > 2:
                    gray = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
                else:
                    gray = self.current_image.copy()
                
                # Aplicar blur primeiro (se especificado)
                if self.gaussian_blur_val.get() > 0:
                    ksize = int(self.gaussian_blur_val.get() * 2) * 2 + 1  # Garantir valor ímpar
                    gray = cv2.GaussianBlur(gray, (ksize, ksize), 0)
                
                # Aplicar threshold
                if self.bw_var.get():
                    # Preto e branco (threshold binário)
                    _, thresh = cv2.threshold(gray, self.threshold_val.get(), 255, cv2.THRESH_BINARY)
                    self.current_image = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
                elif self.threshold_val.get() < 255:
                    # Threshold adaptativo
                    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                cv2.THRESH_BINARY, 11, 2)
                    if len(self.current_image.shape) > 2:
                        # Substituir o canal de luminância
                        hsv = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2HSV)
                        hsv[..., 2] = thresh
                        self.current_image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
                
                # Aplicar deskew
                if self.deskew_var.get():
                    if len(self.current_image.shape) > 2:
                        gray_for_deskew = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
                        deskewed = self.deskew(gray_for_deskew)
                        self.current_image = cv2.cvtColor(deskewed, cv2.COLOR_GRAY2BGR)
                    else:
                        self.current_image = self.deskew(self.current_image)
                
                # Remover ruído
                if self.denoise_var.get():
                    if len(self.current_image.shape) > 2:
                        self.current_image = cv2.fastNlMeansDenoisingColored(
                            self.current_image, None, 10, 10, 7, 21
                        )
                    else:
                        self.current_image = cv2.fastNlMeansDenoising(
                            self.current_image, None, 10, 7, 21
                        )
                
                # Inverter cores
                if self.invert_var.get():
                    self.current_image = cv2.bitwise_not(self.current_image)
                
                # Salvar a imagem processada para OCR
                self.processed_image = self.current_image.copy()
                
                # Aplicar zoom e atualizar a interface
                self.display_image()
        except Exception as e:
            error_message = f"Erro ao atualizar preview: {str(e)}"
            self.root.after(0, lambda msg=error_message: self.status_var.set(msg))
            import traceback
            print(f"Erro detalhado: {traceback.format_exc()}")  # Debug para mostrar o erro completo
    
    def on_zoom_slider_change(self, value):
        """Atualiza o zoom com base no valor do slider"""
        value = float(value)
        self.zoom_factor = value / 100
        self.update_preview()

    def start_pan_mode(self, event):
        """Ativa o modo de navegação com o mouse quando a barra de espaço é pressionada"""
        self.canvas.config(cursor="hand2")  # Mudar o cursor para mão
    
    def stop_pan_mode(self, event):
        """Desativa o modo de navegação quando a barra de espaço é liberada"""
        self.canvas.config(cursor="")  # Restaurar cursor padrão
        self.panning = False
    
    def start_pan(self, event):
        """Inicia a navegação com o mouse"""
        # Verificar se a barra de espaço está pressionada (modo pan ativo)
        if self.canvas.cget("cursor") == "hand2":
            self.panning = True
            self.pan_start_x = event.x
            self.pan_start_y = event.y
    
    def pan_image(self, event):
        """Move a imagem durante a navegação com o mouse"""
        if self.panning:
            # Calcular a diferença de posição
            dx = event.x - self.pan_start_x
            dy = event.y - self.pan_start_y
            
            # Obter a posição atual da visualização
            x_pos = self.canvas.canvasx(0)
            y_pos = self.canvas.canvasy(0)
            
            # Mover a visualização
            self.canvas.xview_moveto((x_pos - dx) / self.canvas.winfo_width())
            self.canvas.yview_moveto((y_pos - dy) / self.canvas.winfo_height())
            
            # Atualizar o ponto de início para o próximo movimento
            self.pan_start_x = event.x
            self.pan_start_y = event.y
    
    def stop_pan(self, event):
        """Finaliza a navegação com o mouse"""
        self.panning = False
    
    def display_image(self):
        """Exibe a imagem processada com zoom no canvas"""
        if self.current_image is None:
            return
        
        # Converter para PIL Image para exibição
        if len(self.current_image.shape) > 2:
            img_pil = Image.fromarray(cv2.cvtColor(self.current_image, cv2.COLOR_BGR2RGB))
        else:
            img_pil = Image.fromarray(self.current_image)
        
        # Aplicar escala com base no zoom para preview
        if self.low_quality_preview.get():
            # Para modo de baixa qualidade, redimensionar primeiro para melhorar performance
            original_size = img_pil.size
            max_preview_size = (800, 600)
            
            # Verificar se a imagem é maior que o preview máximo
            if original_size[0] > max_preview_size[0] or original_size[1] > max_preview_size[1]:
                # Calcular proporção para redimensionar
                ratio = min(max_preview_size[0] / original_size[0], max_preview_size[1] / original_size[1])
                new_size = (int(original_size[0] * ratio), int(original_size[1] * ratio))
                img_pil = img_pil.resize(new_size, Image.LANCZOS)
        
        # Aplicar zoom
        width, height = img_pil.size
        new_width = int(width * self.zoom_factor)
        new_height = int(height * self.zoom_factor)
        
        if new_width > 0 and new_height > 0:  # Evitar erro com dimensões inválidas
            img_pil = img_pil.resize((new_width, new_height), Image.LANCZOS)
        
        # Converter para PhotoImage
        self.tk_image = ImageTk.PhotoImage(img_pil)
        
        # Atualizar label com a nova imagem
        self.image_label.config(image=self.tk_image)
        
        # Atualizar região rolável do canvas
        self.canvas.config(scrollregion=self.canvas.bbox(self.canvas_window))
        
        # Atualizar label de zoom
        zoom_percentage = int(self.zoom_factor * 100)
        self.zoom_label.config(text=f"{zoom_percentage}%")
        
        # Atualizar slider de zoom
        self.zoom_slider.set(zoom_percentage)
        
        # Atualizar status
        self.status_var.set("Pronto")
        self.root.update_idletasks()
    
    def mouse_wheel_zoom(self, event):
        """Manipula o zoom com a roda do mouse"""
        # Determinar direção do zoom
        if event.num == 4 or event.delta > 0:  # Zoom in
            self.zoom_in()
        elif event.num == 5 or event.delta < 0:  # Zoom out
            self.zoom_out()
        return "break"  # Prevenir comportamento padrão
    
    def zoom_in(self):
        """Aumenta o zoom da imagem"""
        if self.zoom_factor < self.max_zoom:
            self.zoom_factor = min(self.zoom_factor * 1.2, self.max_zoom)
            self.update_preview()
    
    def zoom_out(self):
        """Diminui o zoom da imagem"""
        if self.zoom_factor > self.min_zoom:
            self.zoom_factor = max(self.zoom_factor / 1.2, self.min_zoom)
            self.update_preview()
    
    def zoom_fit(self):
        """Ajusta o zoom para encaixar a imagem na janela"""
        if self.processed_image is None:
            return
        
        # Obter dimensões
        img_height, img_width = self.processed_image.shape[:2]
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # Calcular zoom para ajustar
        width_ratio = canvas_width / img_width
        height_ratio = canvas_height / img_height
        
        # Usar o menor ratio para garantir que toda a imagem é visível
        self.zoom_factor = min(width_ratio, height_ratio) * 0.9  # 90% do espaço para manter margem
        self.update_preview()
    
    def deskew(self, image):
        """Corrige a inclinação da imagem"""
        # Criar cópia para evitar modificar a original
        img_copy = image.copy()
        
        # Limitar tamanho para deskew para melhorar performance
        if self.low_quality_preview.get():
            max_size = 1000
            h, w = img_copy.shape[:2]
            if h > max_size or w > max_size:
                scale = max_size / max(h, w)
                img_copy = cv2.resize(img_copy, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
        
        coords = np.column_stack(np.where(img_copy > 0))
        if len(coords) <= 10:  # Verificar se há pontos suficientes
            return image
            
        angle = cv2.minAreaRect(coords)[-1]
        
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
            
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        
        return rotated
    
    def process_ocr(self):
        """Processa a imagem usando OCR e adiciona ao histórico"""
        if self.processed_image is None and self.original_image is None:
            self.status_var.set("Erro: Abra uma imagem primeiro")
            return
        
        # Verificar Tesseract
        if not self.tesseract_available:
            tk.messagebox.showinfo(
                "Tesseract não encontrado",
                "O Tesseract OCR não está instalado ou configurado corretamente.\n\n"
                "Para instalar no Windows:\n"
                "1. Baixe em: https://github.com/UB-Mannheim/tesseract/wiki\n"
                "2. Durante a instalação, marque a opção 'Additional language data (download)'\n"
                "3. Selecione o idioma português\n"
                "4. Após instalação, reinicie este programa\n"
                "5. Se o erro persistir, descomente a linha no código:\n"
                "   pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'\n"
                "   ajustando o caminho conforme necessário."
            )
            return
        
        # Primeiro aplicar ajustes em alta qualidade se estiver em modo de preview
        if self.low_quality_preview.get():
            self.apply_adjustments()
            # Esperar um pouco para garantir que os ajustes foram aplicados
            self.root.after(500, self._process_ocr_thread)
        else:
            self._process_ocr_thread()
    
    def _process_ocr_thread(self):
        """Executa o OCR em uma thread separada"""
        # Verificar se a imagem foi processada em alta qualidade
        if self.processed_image is None:
            self.status_var.set("Erro: Imagem não processada")
            return
            
        self.status_var.set("Processando OCR...")
        self.root.update_idletasks()  # Atualizar interface para mostrar status
        
        # Iniciar thread para OCR
        threading.Thread(target=self._do_ocr_processing, daemon=True).start()
    
    def _do_ocr_processing(self):
        """Realiza o processamento OCR na thread"""
        try:
            # Verificar se o Tesseract está instalado
            try:
                pytesseract.get_tesseract_version()
            except pytesseract.TesseractNotFoundError:
                error_message = "Tesseract OCR não encontrado. Verifique se está instalado corretamente."
                self.root.after(0, lambda msg=error_message: self.status_var.set(msg))
                return
                
            # Configurações de OCR para melhorar reconhecimento de cupons fiscais
            custom_config = '--oem 3 --psm 6 -l por'  # OEM 3 = motor padrão, PSM 6 = bloco uniforme de texto
            
            # Obter imagem para OCR - usar processada em alta qualidade
            with self.processing_lock:
                ocr_image = self.processed_image.copy()
            
            text = pytesseract.image_to_string(ocr_image, config=custom_config)
            
            # Adicionar ao histórico
            timestamp = datetime.now().strftime('%H:%M:%S')
            version_info = {
                'timestamp': timestamp,
                'brightness': self.brightness_val.get(),
                'contrast': self.contrast_val.get(),
                'threshold': self.threshold_val.get(),
                'gaussian': self.gaussian_blur_val.get(),
                'sharpen': self.sharpen_val.get(),
                'deskew': self.deskew_var.get(),
                'denoise': self.denoise_var.get(),
                'invert': self.invert_var.get(),
                'text': text,
                'image': ocr_image  # Salvar uma cópia da imagem processada
            }
            
            # Atualizar UI no thread principal
            self.root.after(0, lambda: self._update_ocr_result(version_info))
        except Exception as e:
            # Capturar o erro em uma variável local para usar no lambda
            error_message = f"Erro no OCR: {str(e)}"
            self.root.after(0, lambda msg=error_message: self.status_var.set(msg))
    
    def _update_ocr_result(self, version_info):
        """Atualiza a UI com os resultados do OCR (chamado pelo thread principal)"""
        self.ocr_history.append(version_info)
        version_idx = len(self.ocr_history) - 1
        self.version_listbox.insert(tk.END, f"Versão {version_idx + 1} - {version_info['timestamp']}")
        self.version_listbox.selection_clear(0, tk.END)
        self.version_listbox.selection_set(version_idx)
        self.version_listbox.see(version_idx)
        
        # Mostrar preview
        self.selected_version = version_idx
        self.show_preview()
        
        self.status_var.set("OCR concluído com sucesso")
    
    def show_preview(self):
        """Exibe uma janela de preview com o texto extraído"""
        if not self.ocr_history or self.selected_version is None:
            return
        
        # Fechar janela anterior se estiver aberta
        if self.preview_window and self.preview_window.winfo_exists():
            self.preview_window.focus()
            return
        
        # Criar nova janela
        self.preview_window = tk.Toplevel(self.root)
        self.preview_window.title("Preview de Texto OCR")
        self.preview_window.geometry("800x600")
        
        # Barra de ferramentas
        toolbar = ttk.Frame(self.preview_window)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Minimizar", command=lambda: self.preview_window.iconify()).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Fechar", command=lambda: self.preview_window.destroy()).pack(side=tk.LEFT, padx=5)
        ttk.Label(toolbar, text=f"Versão {self.selected_version + 1}").pack(side=tk.RIGHT, padx=5)
        
        # Área de texto
        text_area = scrolledtext.ScrolledText(self.preview_window, wrap=tk.WORD, font=("Courier New", 10))
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Inserir texto
        text_area.delete(1.0, tk.END)
        text_area.insert(tk.END, self.ocr_history[self.selected_version]['text'])
        
        # Estatísticas
        stats_frame = ttk.LabelFrame(self.preview_window, text="Estatísticas")
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        version = self.ocr_history[self.selected_version]
        stats_text = (
            f"Brilho: {version['brightness']:.2f} | "
            f"Contraste: {version['contrast']:.2f} | "
            f"Threshold: {version['threshold']} | "
            f"Gaussian Blur: {version['gaussian']} | "
            f"Nitidez: {version['sharpen']:.2f} | "
            f"Corrigir Inclinação: {'Sim' if version['deskew'] else 'Não'} | "
            f"Remover Ruído: {'Sim' if version['denoise'] else 'Não'} | "
            f"Inverter: {'Sim' if version['invert'] else 'Não'}"
        )
        
        ttk.Label(stats_frame, text=stats_text).pack(padx=5, pady=5)
        
        # Avaliação
        rating_frame = ttk.LabelFrame(self.preview_window, text="Avaliação")
        rating_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(rating_frame, text="O resultado está satisfatório?").pack(padx=5, pady=5)
        
        buttons_frame = ttk.Frame(rating_frame)
        buttons_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(buttons_frame, text="Bom", command=lambda: self.rate_result(5)).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Razoável", command=lambda: self.rate_result(3)).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Ruim", command=lambda: self.rate_result(1)).pack(side=tk.LEFT, padx=5)
        
        # Centralizar e dar foco
        self.preview_window.update_idletasks()
        width = self.preview_window.winfo_width()
        height = self.preview_window.winfo_height()
        x = (self.preview_window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.preview_window.winfo_screenheight() // 2) - (height // 2)
        self.preview_window.geometry('{}x{}+{}+{}'.format(width, height, x, y))
        self.preview_window.focus_set()
    
    def on_version_select(self, event):
        """Evento ao selecionar uma versão da lista"""
        if not self.version_listbox.curselection():
            return
        
        self.selected_version = self.version_listbox.curselection()[0]
    
    def apply_selected_version(self):
        """Aplica os ajustes da versão selecionada aos controles"""
        if self.selected_version is None or self.selected_version >= len(self.ocr_history):
            return
        
        version = self.ocr_history[self.selected_version]
        
        self.brightness_val.set(version['brightness'])
        self.contrast_val.set(version['contrast'])
        self.threshold_val.set(version['threshold'])
        self.gaussian_blur_val.set(version['gaussian'])
        self.sharpen_val.set(version['sharpen'])
        self.deskew_var.set(version['deskew'])
        self.denoise_var.set(version['denoise'])
        self.invert_var.set(version['invert'])
        
        self.update_preview()
        self.status_var.set(f"Aplicada Versão {self.selected_version + 1}")
    
    def reset_image(self):
        """Restaura a imagem original e redefine todos os controles"""
        if self.original_image is None:
            return
        
        self.brightness_val.set(1.0)
        self.contrast_val.set(1.0)
        self.threshold_val.set(127)
        self.gaussian_blur_val.set(0)
        self.sharpen_val.set(1.0)
        self.deskew_var.set(False)
        self.denoise_var.set(False)
        self.invert_var.set(False)
        
        self.current_image = self.original_image.copy()
        self.zoom_factor = 1.0
        self.update_preview()
        self.status_var.set("Imagem restaurada para o original")
    
    def rate_result(self, rating):
        """Salva a avaliação de um resultado OCR"""
        if self.selected_version is not None and self.selected_version < len(self.ocr_history):
            self.ocr_history[self.selected_version]['rating'] = rating
            self.status_var.set(f"Avaliação registrada para Versão {self.selected_version + 1}")

    def check_tesseract(self):
        """Verifica se o Tesseract está instalado e disponível"""
        try:
            version = pytesseract.get_tesseract_version()
            print(f"Tesseract encontrado, versão: {version}")
            return True
        except pytesseract.TesseractNotFoundError:
            print("Tesseract OCR não foi encontrado!")
            return False
        except Exception as e:
            print(f"Erro ao verificar Tesseract: {str(e)}")
            return False

    def show_tesseract_info(self, event):
        """Mostra informações sobre o status do Tesseract"""
        x, y, _, _ = event.widget.bbox("insert")
        x += event.widget.winfo_rootx() + 25
        y += event.widget.winfo_rooty() + 25
        
        # Criar janela de tooltip
        self.tesseract_tooltip = tk.Toplevel(self.root)
        self.tesseract_tooltip.wm_overrideredirect(True)
        self.tesseract_tooltip.wm_geometry(f"+{x}+{y}")
        
        if self.tesseract_available:
            texto = "Tesseract OCR disponível. Use o botão 'Extrair Texto' para processar imagens."
            bg_color = "#f0f9e8"  # Verde claro
        else:
            texto = ("O Tesseract OCR não foi encontrado.\n"
                    "Instale o Tesseract para habilitar as funções de OCR.\n"
                    "Veja o README para instruções de instalação.")
            bg_color = "#ffebee"  # Vermelho claro
            
        frame = ttk.Frame(self.tesseract_tooltip, borderwidth=1, relief="solid")
        frame.pack(fill="both", expand=True)
        
        label = ttk.Label(frame, text=texto, justify="left", background=bg_color, padding=(5,3))
        label.pack()
    
    def hide_tesseract_info(self, event):
        """Esconde o tooltip de informações do Tesseract"""
        if self.tesseract_tooltip:
            self.tesseract_tooltip.destroy()
            self.tesseract_tooltip = None

    def check_tesseract_installation(self):
        """Verifica novamente se o Tesseract foi instalado e atualiza o status"""
        previous_status = self.tesseract_available
        self.tesseract_available = self.check_tesseract()
        
        if not previous_status and self.tesseract_available:
            # Se mudou de indisponível para disponível
            tk.messagebox.showinfo(
                "Tesseract Encontrado!",
                "O Tesseract OCR foi detectado com sucesso!\n"
                "Agora você pode usar as funções de OCR."
            )
            # Atualizar o indicador de status
            self.tesseract_label.configure(
                text="OCR: Disponível ✓", 
                foreground="green"
            )
            self.status_var.set("Tesseract OCR detectado com sucesso")
        elif not self.tesseract_available:
            # Continua indisponível
            tk.messagebox.showwarning(
                "Tesseract Não Encontrado",
                "O Tesseract OCR ainda não foi detectado.\n\n"
                "Certifique-se que:\n"
                "1. A instalação foi concluída\n"
                "2. O caminho está correto no código (se necessário)\n"
                "3. Você reiniciou o programa (recomendado)"
            )
        
        return self.tesseract_available
    
    def show_tesseract_instructions(self):
        """Exibe instruções sobre como instalar o Tesseract"""
        instruction_window = tk.Toplevel(self.root)
        instruction_window.title("Como Instalar o Tesseract OCR")
        instruction_window.geometry("650x500")
        
        # Frame de conteúdo
        content_frame = ttk.Frame(instruction_window, padding=15)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = ttk.Label(content_frame, text="Instalação do Tesseract OCR", 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 15), anchor=tk.W)
        
        # Instruções
        instructions_text = (
            "Para utilizar a funcionalidade de OCR (reconhecimento de texto), "
            "você precisa instalar o Tesseract OCR no seu sistema.\n\n"
            "Instruções para Windows:\n\n"
            "1. Baixe o instalador em:\n"
            "   https://github.com/UB-Mannheim/tesseract/wiki\n\n"
            "2. Execute o instalador e marque a opção 'Additional language data (download)'\n\n"
            "3. Selecione o idioma Português durante a instalação\n\n"
            "4. Mantenha o caminho de instalação padrão (recomendado):\n"
            "   C:\\Program Files\\Tesseract-OCR\\\n\n"
            "5. Após a instalação, reinicie este programa\n\n"
            "6. Se o erro persistir, você pode precisar definir manualmente o caminho no código:\n"
            "   Abra o arquivo ocr_enhancer.py e descomente a linha:\n"
            "   pytesseract.pytesseract.tesseract_cmd = r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'\n"
            "   ajustando o caminho conforme necessário."
        )
        
        instructions = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD)
        instructions.pack(fill=tk.BOTH, expand=True, pady=10)
        instructions.insert(tk.END, instructions_text)
        instructions.configure(font=("Arial", 10), state="disabled")
        
        # Botões
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            button_frame, 
            text="Abrir Site do Tesseract", 
            command=lambda: self.open_url("https://github.com/UB-Mannheim/tesseract/wiki")
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            button_frame, 
            text="Verificar Instalação", 
            command=lambda: [self.check_tesseract_installation(), instruction_window.destroy() if self.tesseract_available else None]
        ).pack(side=tk.LEFT)
        
        ttk.Button(
            button_frame, 
            text="Fechar", 
            command=instruction_window.destroy
        ).pack(side=tk.RIGHT)
        
        # Centralizar
        instruction_window.update_idletasks()
        width = instruction_window.winfo_width()
        height = instruction_window.winfo_height()
        x = (instruction_window.winfo_screenwidth() // 2) - (width // 2)
        y = (instruction_window.winfo_screenheight() // 2) - (height // 2)
        instruction_window.geometry('{}x{}+{}+{}'.format(width, height, x, y))
    
    def open_url(self, url):
        """Abre uma URL no navegador padrão"""
        import webbrowser
        webbrowser.open(url)

    def adjust_brightness_contrast(self, image, brightness=1.0, contrast=1.0):
        """Ajusta o brilho e contraste da imagem"""
        # Aplicar brilho
        beta = (brightness - 1.0) * 100  # Convertendo para o range esperado pelo OpenCV
        
        # Aplicar contraste
        alpha = contrast  # Fator de contraste
        
        # Aplicar transformação
        adjusted = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)
        
        return adjusted
    
    def sharpen_image(self, image, amount=1.0):
        """Aplica filtro de nitidez à imagem"""
        if amount <= 1.0:
            return image
            
        # Converter para escala de cinza se for colorida
        if len(image.shape) > 2:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
            
        # Aplicar blur
        blur = cv2.GaussianBlur(gray, (0, 0), 3)
        
        # Calcular máscara de nitidez
        unsharp_mask = cv2.addWeighted(gray, 1.5, blur, -0.5, 0)
        
        # Aplicar à imagem original
        if len(image.shape) > 2:
            # Para imagem colorida, aplicar a máscara a cada canal
            result = image.copy()
            for i in range(3):
                result[:,:,i] = cv2.addWeighted(image[:,:,i], 1.0, unsharp_mask, amount - 1.0, 0)
        else:
            # Para imagem em escala de cinza
            result = cv2.addWeighted(image, 1.0, unsharp_mask, amount - 1.0, 0)
            
        return result

    def save_image(self):
        """Salva a imagem processada como JPG ou PNG"""
        if self.processed_image is None and self.current_image is None:
            self.status_var.set("Erro: Nenhuma imagem para salvar")
            return
        
        # Criar janela para opções de salvamento
        save_options = tk.Toplevel(self.root)
        save_options.title("Opções de Salvamento")
        save_options.geometry("400x300")
        save_options.resizable(False, False)
        save_options.transient(self.root)
        save_options.grab_set()
        
        # Configurar frame principal
        main_frame = ttk.Frame(save_options, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        ttk.Label(main_frame, text="Opções de Salvamento", font=("Arial", 12, "bold")).pack(pady=(0, 15))
        
        # Formato
        format_frame = ttk.LabelFrame(main_frame, text="Formato da Imagem")
        format_frame.pack(fill=tk.X, pady=10)
        
        format_var = tk.StringVar(value="png")
        ttk.Radiobutton(format_frame, text="PNG (Sem Perda, Transparência)", value="png", 
                      variable=format_var).pack(anchor=tk.W, padx=10, pady=3)
        ttk.Radiobutton(format_frame, text="JPEG (Menor Tamanho)", value="jpeg", 
                      variable=format_var).pack(anchor=tk.W, padx=10, pady=3)
        ttk.Radiobutton(format_frame, text="TIFF (Alta Qualidade)", value="tiff", 
                      variable=format_var).pack(anchor=tk.W, padx=10, pady=3)
        ttk.Radiobutton(format_frame, text="BMP (Compatibilidade)", value="bmp", 
                      variable=format_var).pack(anchor=tk.W, padx=10, pady=3)
        
        # Qualidade (para JPEG)
        quality_frame = ttk.LabelFrame(main_frame, text="Qualidade (JPEG)")
        quality_frame.pack(fill=tk.X, pady=10)
        
        quality_var = tk.IntVar(value=95)
        quality_scale = ttk.Scale(quality_frame, from_=10, to=100, variable=quality_var, 
                                orient="horizontal", length=200)
        quality_scale.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.X, expand=True)
        
        quality_label = ttk.Label(quality_frame, text="95%", width=5)
        quality_label.pack(side=tk.RIGHT, padx=10)
        
        # Atualizar label quando o slider mover
        def update_quality_label(*args):
            quality_label.config(text=f"{quality_var.get()}%")
        
        quality_var.trace_add("write", update_quality_label)
        
        # Botões
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=15)
        
        ttk.Button(button_frame, text="Cancelar", 
                  command=save_options.destroy).pack(side=tk.RIGHT, padx=5)
        
        def save_with_options():
            self._save_with_options(format_var.get(), quality_var.get())
            save_options.destroy()
            
        ttk.Button(button_frame, text="Salvar", 
                  command=save_with_options).pack(side=tk.RIGHT, padx=5)
        
        # Centralizar a janela
        save_options.update_idletasks()
        width = save_options.winfo_width()
        height = save_options.winfo_height()
        x = (save_options.winfo_screenwidth() // 2) - (width // 2)
        y = (save_options.winfo_screenheight() // 2) - (height // 2)
        save_options.geometry('{}x{}+{}+{}'.format(width, height, x, y))
        
    def _save_with_options(self, format_type, quality):
        """Salva a imagem com as opções selecionadas"""
        
        # Determinar extensão baseada no formato
        if format_type == "png":
            default_ext = ".png"
            file_types = [("Imagem PNG", "*.png")]
        elif format_type == "jpeg":
            default_ext = ".jpg"
            file_types = [("Imagem JPEG", "*.jpg;*.jpeg")]
        elif format_type == "tiff":
            default_ext = ".tiff"
            file_types = [("Imagem TIFF", "*.tiff;*.tif")]
        elif format_type == "bmp":
            default_ext = ".bmp"
            file_types = [("Imagem BMP", "*.bmp")]
        
        # Adicionar opção para todos os formatos
        file_types.append(("Todos os Arquivos", "*.*"))
        
        # Usar a imagem processada se disponível, caso contrário usar a atual
        img_to_save = self.processed_image if self.processed_image is not None else self.current_image
        
        # Solicitar local e nome para salvar
        file_path = filedialog.asksaveasfilename(
            title="Salvar Imagem Como",
            defaultextension=default_ext,
            filetypes=file_types
        )
        
        if not file_path:
            return  # Usuário cancelou
        
        try:
            # Converter BGR para RGB (necessário para PIL)
            if len(img_to_save.shape) > 2:
                img_rgb = cv2.cvtColor(img_to_save, cv2.COLOR_BGR2RGB)
            else:
                # Se for grayscale, converter para RGB
                img_rgb = cv2.cvtColor(img_to_save, cv2.COLOR_GRAY2RGB)
            
            # Converter para PIL Image
            pil_img = Image.fromarray(img_rgb)
            
            # Salvar no formato escolhido com as opções definidas
            if format_type == "jpeg":
                pil_img.save(file_path, "JPEG", quality=quality)
                self.status_var.set(f"Imagem salva como JPEG ({quality}%): {os.path.basename(file_path)}")
            elif format_type == "png":
                pil_img.save(file_path, "PNG")
                self.status_var.set(f"Imagem salva como PNG: {os.path.basename(file_path)}")
            elif format_type == "tiff":
                pil_img.save(file_path, "TIFF")
                self.status_var.set(f"Imagem salva como TIFF: {os.path.basename(file_path)}")
            elif format_type == "bmp":
                pil_img.save(file_path, "BMP")
                self.status_var.set(f"Imagem salva como BMP: {os.path.basename(file_path)}")
                
        except Exception as e:
            self.status_var.set(f"Erro ao salvar imagem: {str(e)}")
            import traceback
            print(f"Erro detalhado ao salvar: {traceback.format_exc()}")  # Debug

if __name__ == "__main__":
    root = tk.Tk()
    app = OCREnhancer(root)
    root.mainloop() 
# 🔍 OCR Enhancer para Cupons Fiscais

[![Python](https://img.shields.io/badge/Python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.5.0+-green.svg)](https://opencv.org/)
[![Tesseract](https://img.shields.io/badge/Tesseract-OCR-orange.svg)](https://github.com/tesseract-ocr/tesseract)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com/seu-usuario/ocr-cupom-fiscal)

[English version below](#ocr-enhancer-for-fiscal-receipts)

## 📋 Índice
- [🌟 Sobre o Projeto](#sobre-o-projeto)
- [✨ Funcionalidades](#funcionalidades)
- [🚀 Instalação](#instalação)
- [📖 Como Usar](#como-usar)
- [🖼️ Screenshots](#screenshots)
- [🔧 Tecnologias](#tecnologias)
- [⚡ Otimizações](#otimizações)
- [🛠️ Solução de Problemas](#solução-de-problemas)
- [🤝 Contribuindo](#contribuindo)
- [📄 Licença](#licença)

## 🌟 Sobre o Projeto

O **OCR Enhancer para Cupons Fiscais** é uma ferramenta profissional de reconhecimento óptico de caracteres (OCR) desenvolvida especificamente para processar imagens de cupons fiscais. Com recursos avançados de pré-processamento de imagem, o programa permite ajustes manuais para melhorar significativamente a precisão do reconhecimento de texto.

### 🎯 **Objetivos**
- **Reconhecimento Preciso**: Extrair texto de cupons fiscais com alta precisão
- **Pré-processamento Inteligente**: Ajustes automáticos e manuais para otimizar imagens
- **Interface Intuitiva**: Controles visuais para ajustes em tempo real
- **Histórico de Versões**: Comparar diferentes configurações de processamento

### 💼 **Casos de Uso**
- 📊 **Contabilidade**: Digitalização de recibos e comprovantes
- 🏢 **Empresas**: Processamento de cupons fiscais em lote
- 📱 **Aplicativos Móveis**: Reconhecimento de texto em tempo real
- 🔍 **Auditoria**: Verificação de documentos fiscais

## ✨ Funcionalidades

### 🎨 **Ajustes de Imagem**
- **Brilho e Contraste**: Controle fino para otimizar visibilidade do texto
- **Nitidez**: Melhoria da definição de caracteres
- **Threshold**: Conversão para preto e branco com controle de limiar
- **Blur**: Suavização para redução de ruído
- **Correção de Inclinação**: Alinhamento automático de documentos tortos

### 🔧 **Opções Avançadas**
- **Remoção de Ruído**: Filtros inteligentes para limpeza de imagem
- **Inversão de Cores**: Útil para documentos com fundo escuro
- **Zoom Interativo**: Ampliação para verificação de detalhes
- **Histórico de Versões**: Salva todas as tentativas para comparação

### 📊 **Visualização e Análise**
- **Preview Paralelo**: Mostra texto extraído e configurações simultaneamente
- **Comparação de Resultados**: Avalie diferentes configurações lado a lado
- **Estatísticas de Processamento**: Tempo de execução e qualidade do OCR
- **Exportação de Resultados**: Salve textos extraídos em diferentes formatos

## 🚀 Instalação

### 📋 **Pré-requisitos**
- **Python 3.6 ou superior**
- **Tesseract OCR** (OBRIGATÓRIO para funcionamento do OCR)
- **Sistema operacional**: Windows, Linux ou macOS
- **Mínimo de 2GB de RAM** recomendado

### 🔧 **Instalação do Tesseract OCR**

#### **Windows** 🪟
1. **Download**: Acesse [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
2. **Instalação**: Execute o instalador e marque "Additional language data"
3. **Idioma**: Selecione "Portuguese" durante a instalação
4. **Caminho**: Instalação padrão em `C:\Program Files\Tesseract-OCR\`
5. **Configuração**: Adicione ao PATH do sistema ou configure no código:
     ```python
     pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
     ```

#### **Linux** 🐧
```bash
sudo apt update
   sudo apt install tesseract-ocr
   sudo apt install tesseract-ocr-por  # Idioma português
   ```

#### **macOS** 🍎
```bash
   brew install tesseract
   brew install tesseract-lang  # Inclui pacotes de idiomas
   ```

### 📦 **Instalação das Dependências Python**

1. **Clone o repositório:**
```bash
git clone https://github.com/seu-usuario/ocr-cupom-fiscal.git
```

2. **Entre no diretório:**
```bash
cd ocr-cupom-fiscal
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Execute o programa:**
```bash
python main.py
```

### 🚀 **Instalação Rápida (Windows)**
```bash
# Usando pip
pip install ocr-cupom-fiscal

# Usando winget
winget install ocr-cupom-fiscal
```

## 📖 Como Usar

### 🎯 **Primeira Execução**
1. **Inicie o programa** - A interface principal será exibida
2. **Verifique o Tesseract** - O programa confirmará se está instalado
3. **Carregue uma imagem** - Use o botão "Abrir Imagem" ou arraste um arquivo
4. **Configure as opções** - Ajuste brilho, contraste e outras configurações
5. **Processe o OCR** - Clique em "Extrair Texto" para reconhecimento

### 🎨 **Ajustes de Imagem**
1. **Controles Básicos**:
   - **Brilho**: Ajuste para imagens muito claras ou escuras
   - **Contraste**: Melhore a diferenciação entre texto e fundo
   - **Nitidez**: Aumente para caracteres borrados
   - **Threshold**: Configure o ponto de corte para conversão B&W

2. **Opções Avançadas**:
   - **Correção de Inclinação**: Para documentos tortos
   - **Remoção de Ruído**: Para imagens com interferências
   - **Inversão de Cores**: Para documentos com fundo escuro

### 🔍 **Processamento OCR**
1. **Configure a qualidade**:
   - **Preview em baixa qualidade**: Para ajustes rápidos
   - **Aplicar Ajustes**: Para processamento em alta qualidade

2. **Execute o reconhecimento**:
   - Clique em "Extrair Texto"
   - Aguarde o processamento
   - Visualize os resultados

3. **Analise os resultados**:
   - Compare diferentes configurações
   - Use o histórico para encontrar a melhor combinação
   - Exporte o texto extraído

### 🎯 **Dicas para Melhores Resultados**
- **Iluminação**: Use imagens bem iluminadas e focadas
- **Resolução**: Mínimo de 300 DPI para melhor precisão
- **Contraste**: Aumente o contraste para cupons desbotados
- **Inclinação**: Use correção automática para documentos tortos
- **Ruído**: Remova ruído apenas quando necessário (torna mais lento)

## 🖼️ Screenshots

### 📱 Interface Principal
![Interface Principal](docs/screenshots/main-interface.png)

### 🎨 Controles de Ajuste
![Controles](docs/screenshots/adjustment-controls.png)

### 🔍 Processamento OCR
![OCR Processing](docs/screenshots/ocr-processing.png)

### 📊 Histórico de Versões
![Version History](docs/screenshots/version-history.png)

> 💡 **Dica**: Clique nas imagens para ampliar

## 🔧 Tecnologias

### 🐍 **Backend**
- **Python 3.6+** - Linguagem principal
- **OpenCV 4.5.0+** - Processamento de imagem avançado
- **Tesseract OCR** - Motor de reconhecimento de texto
- **NumPy** - Computação numérica e arrays
- **Pillow (PIL)** - Manipulação de imagens

### 🎨 **Frontend**
- **Tkinter** - Interface gráfica nativa e responsiva
- **Canvas personalizado** - Visualização de imagem interativa
- **Controles deslizantes** - Ajustes em tempo real
- **Temas personalizáveis** - Interface moderna e intuitiva

### ⚡ **Performance**
- **Processamento assíncrono** - Interface responsiva durante OCR
- **Cache de imagens** - Otimização de memória
- **Modo preview** - Ajustes rápidos em baixa qualidade
- **Threading inteligente** - Não trava a interface

## ⚡ Otimizações

### 🚀 **Modo Preview Rápido**
- **Redimensionamento automático** para ajustes em tempo real
- **Atualização com atraso** para evitar múltiplas operações
- **Cache de configurações** para melhor performance

### 💾 **Gerenciamento de Memória**
- **Carregamento lazy** de imagens grandes
- **Liberação automática** de recursos não utilizados
- **Otimização de arrays** NumPy para processamento

### 🔄 **Processamento Assíncrono**
- **OCR em thread separada** para não travar a interface
- **Barra de progresso** para operações longas
- **Cancelamento de operações** em andamento

## 🛠️ Solução de Problemas

### ❌ **Erro "Tesseract não encontrado"**
- **Verifique a instalação** do Tesseract OCR
- **Configure o caminho** no código se necessário
- **Reinicie o programa** após a instalação
- **Verifique o PATH** do sistema

### 🔍 **OCR não funciona ou resultados ruins**
- **Verifique a qualidade** da imagem de entrada
- **Ajuste contraste e threshold** para melhor diferenciação
- **Use correção de inclinação** para documentos tortos
- **Tente inversão de cores** para fundos escuros

### 🐌 **Programa lento**
- **Mantenha "Preview em baixa qualidade"** ativado
- **Evite remoção de ruído** em imagens grandes
- **Recorte imagens muito grandes** em partes menores
- **Use preview mode** para ajustes, depois aplique em alta qualidade

### 💥 **Erros durante o processamento**
- **Reinicie o programa** e recarregue a imagem
- **Verifique a mensagem de erro** no console
- **Reduza o tamanho da imagem** se for muito grande
- **Verifique a memória disponível** no sistema

## 🤝 Contribuindo

### 📝 **Como Contribuir**
1. **Fork o projeto**
2. **Crie uma branch** para sua feature (`git checkout -b feature/AmazingFeature`)
3. **Commit suas mudanças** (`git commit -m 'Add some AmazingFeature'`)
4. **Push para a branch** (`git push origin feature/AmazingFeature`)
5. **Abra um Pull Request**

### 🐛 **Reportando Bugs**
- Use o [GitHub Issues](https://github.com/seu-usuario/ocr-cupom-fiscal/issues)
- Inclua informações detalhadas sobre o problema
- Adicione screenshots quando possível
- Especifique seu sistema operacional e versão do Python

### 💡 **Sugestões de Features**
- Abra uma [Discussion](https://github.com/seu-usuario/ocr-cupom-fiscal/discussions)
- Descreva detalhadamente a funcionalidade desejada
- Explique o benefício para os usuários
- Considere implementar você mesmo e fazer um PR!

## 📄 Licença

Este projeto está licenciado sob a **MIT License** - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

---

# 🔍 OCR Enhancer for Fiscal Receipts

[![Python](https://img.shields.io/badge/Python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.5.0+-green.svg)](https://opencv.org/)
[![Tesseract](https://img.shields.io/badge/Tesseract-OCR-orange.svg)](https://github.com/tesseract-ocr/tesseract)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com/your-username/ocr-cupom-fiscal)

## 📋 Table of Contents
- [🌟 About the Project](#about-the-project)
- [✨ Features](#features)
- [🚀 Installation](#installation)
- [📖 How to Use](#how-to-use)
- [🖼️ Screenshots](#screenshots-1)
- [🔧 Technologies](#technologies-1)
- [⚡ Optimizations](#optimizations)
- [🛠️ Troubleshooting](#troubleshooting)
- [🤝 Contributing](#contributing-1)
- [📄 License](#license-1)

## 🌟 About the Project

**OCR Enhancer for Fiscal Receipts** is a professional optical character recognition (OCR) tool developed specifically for processing fiscal receipt images. With advanced image preprocessing features, the program allows manual adjustments to significantly improve text recognition accuracy.

### 🎯 **Goals**
- **Accurate Recognition**: Extract text from fiscal receipts with high precision
- **Smart Preprocessing**: Automatic and manual adjustments to optimize images
- **Intuitive Interface**: Visual controls for real-time adjustments
- **Version History**: Compare different processing configurations

### 💼 **Use Cases**
- 📊 **Accounting**: Digitization of receipts and vouchers
- 🏢 **Businesses**: Batch processing of fiscal receipts
- 📱 **Mobile Apps**: Real-time text recognition
- 🔍 **Auditing**: Verification of fiscal documents

## ✨ Features

### 🎨 **Image Adjustments**
- **Brightness and Contrast**: Fine control to optimize text visibility
- **Sharpness**: Improve character definition
- **Threshold**: Convert to black and white with threshold control
- **Blur**: Smoothing for noise reduction
- **Skew Correction**: Automatic alignment of tilted documents

### 🔧 **Advanced Options**
- **Noise Removal**: Intelligent filters for image cleaning
- **Color Inversion**: Useful for documents with dark backgrounds
- **Interactive Zoom**: Magnification for detail verification
- **Version History**: Save all attempts for comparison

### 📊 **Visualization and Analysis**
- **Parallel Preview**: Show extracted text and settings simultaneously
- **Result Comparison**: Evaluate different configurations side by side
- **Processing Statistics**: Execution time and OCR quality
- **Result Export**: Save extracted texts in different formats

## 🚀 Installation

### 📋 **Prerequisites**
- **Python 3.6 or higher**
- **Tesseract OCR** (REQUIRED for OCR functionality)
- **Operating System**: Windows, Linux, or macOS
- **Minimum 2GB RAM** recommended

### 🔧 **Tesseract OCR Installation**

#### **Windows** 🪟
1. **Download**: Visit [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
2. **Installation**: Run the installer and check "Additional language data"
3. **Language**: Select "Portuguese" during installation
4. **Path**: Default installation in `C:\Program Files\Tesseract-OCR\`
5. **Configuration**: Add to system PATH or configure in code:
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

#### **Linux** 🐧
```bash
sudo apt update
sudo apt install tesseract-ocr
sudo apt install tesseract-ocr-por  # Portuguese language
```

#### **macOS** 🍎
```bash
brew install tesseract
brew install tesseract-lang  # Includes language packages
```

### 📦 **Python Dependencies Installation**

1. **Clone the repository:**
```bash
git clone https://github.com/your-username/ocr-cupom-fiscal.git
```

2. **Enter the directory:**
```bash
cd ocr-cupom-fiscal
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the program:**
```bash
   python main.py
   ```

### 🚀 **Quick Installation (Windows)**
```bash
# Using pip
pip install ocr-cupom-fiscal

# Using winget
winget install ocr-cupom-fiscal
```

## 📖 How to Use

### 🎯 **First Run**
1. **Start the program** - The main interface will be displayed
2. **Check Tesseract** - The program will confirm if it's installed
3. **Load an image** - Use the "Open Image" button or drag a file
4. **Configure options** - Adjust brightness, contrast and other settings
5. **Process OCR** - Click "Extract Text" for recognition

### 🎨 **Image Adjustments**
1. **Basic Controls**:
   - **Brightness**: Adjust for very bright or dark images
   - **Contrast**: Improve differentiation between text and background
   - **Sharpness**: Increase for blurred characters
   - **Threshold**: Configure cutoff point for B&W conversion

2. **Advanced Options**:
   - **Skew Correction**: For tilted documents
   - **Noise Removal**: For images with interference
   - **Color Inversion**: For documents with dark backgrounds

### 🔍 **OCR Processing**
1. **Configure quality**:
   - **Low quality preview**: For quick adjustments
   - **Apply Adjustments**: For high quality processing

2. **Execute recognition**:
   - Click "Extract Text"
   - Wait for processing
   - View results

3. **Analyze results**:
   - Compare different configurations
   - Use history to find the best combination
   - Export extracted text

### 🎯 **Tips for Better Results**
- **Lighting**: Use well-lit and focused images
- **Resolution**: Minimum 300 DPI for better accuracy
- **Contrast**: Increase contrast for faded receipts
- **Skew**: Use automatic correction for tilted documents
- **Noise**: Remove noise only when necessary (slows down)

## 🖼️ Screenshots

### 📱 Main Interface
![Main Interface](docs/screenshots/main-interface.png)

### 🎨 Adjustment Controls
![Controls](docs/screenshots/adjustment-controls.png)

### 🔍 OCR Processing
![OCR Processing](docs/screenshots/ocr-processing.png)

### 📊 Version History
![Version History](docs/screenshots/version-history.png)

> 💡 **Tip**: Click on images to enlarge

## 🔧 Technologies

### 🐍 **Backend**
- **Python 3.6+** - Main language
- **OpenCV 4.5.0+** - Advanced image processing
- **Tesseract OCR** - Text recognition engine
- **NumPy** - Numerical computation and arrays
- **Pillow (PIL)** - Image manipulation

### 🎨 **Frontend**
- **Tkinter** - Native and responsive graphical interface
- **Custom Canvas** - Interactive image visualization
- **Slider Controls** - Real-time adjustments
- **Customizable Themes** - Modern and intuitive interface

### ⚡ **Performance**
- **Asynchronous processing** - Responsive interface during OCR
- **Image caching** - Memory optimization
- **Preview mode** - Quick adjustments in low quality
- **Smart threading** - Doesn't freeze the interface

## ⚡ Optimizations

### 🚀 **Fast Preview Mode**
- **Automatic resizing** for real-time adjustments
- **Delayed updates** to avoid multiple operations
- **Configuration caching** for better performance

### 💾 **Memory Management**
- **Lazy loading** of large images
- **Automatic cleanup** of unused resources
- **NumPy array optimization** for processing

### 🔄 **Asynchronous Processing**
- **OCR in separate thread** to not freeze the interface
- **Progress bar** for long operations
- **Operation cancellation** in progress

## 🛠️ Troubleshooting

### ❌ **Error "Tesseract not found"**
- **Check Tesseract installation**
- **Configure path** in code if necessary
- **Restart the program** after installation
- **Check system PATH**

### 🔍 **OCR doesn't work or poor results**
- **Check input image quality**
- **Adjust contrast and threshold** for better differentiation
- **Use skew correction** for tilted documents
- **Try color inversion** for dark backgrounds

### 🐌 **Program slow**
- **Keep "Low quality preview"** enabled
- **Avoid noise removal** in large images
- **Crop very large images** into smaller parts
- **Use preview mode** for adjustments, then apply in high quality

### 💥 **Errors during processing**
- **Restart the program** and reload the image
- **Check error message** in console
- **Reduce image size** if too large
- **Check available memory** in system

## 🤝 Contributing

### 📝 **How to Contribute**
1. **Fork the project**
2. **Create a branch** for your feature (`git checkout -b feature/AmazingFeature`)
3. **Commit your changes** (`git commit -m 'Add some AmazingFeature'`)
4. **Push to the branch** (`git push origin feature/AmazingFeature`)
5. **Open a Pull Request**

### 🐛 **Reporting Bugs**
- Use [GitHub Issues](https://github.com/your-username/ocr-cupom-fiscal/issues)
- Include detailed information about the problem
- Add screenshots when possible
- Specify your operating system and Python version

### 💡 **Feature Suggestions**
- Open a [Discussion](https://github.com/your-username/ocr-cupom-fiscal/discussions)
- Describe the desired functionality in detail
- Explain the benefit for users
- Consider implementing it yourself and making a PR!

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🌟 **Star History**

[![Star History Chart](https://api.star-history.com/svg?repos=seu-usuario/ocr-cupom-fiscal&type=Date)](https://star-history.com/#seu-usuario/ocr-cupom-fiscal&Date)

---

## 📞 **Support & Contact**

- 🐛 **Issues**: [GitHub Issues](https://github.com/seu-usuario/ocr-cupom-fiscal/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/seu-usuario/ocr-cupom-fiscal/discussions)
- 📧 **Email**: seu-email@exemplo.com
- 🌐 **Website**: [https://ocr-cupom-fiscal.com](https://ocr-cupom-fiscal.com)

---

**⭐ If this project helped you, consider giving it a star! ⭐** 
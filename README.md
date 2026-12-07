## Entrega Única de Testes Funcionais Automatizados — UEA

Trabalho individual da equipe Xerente com único membro sendo Lucas Lima Carioca. A suíte de interface usa Selenium e pytest. A [matriz de rastreabilidade](docs/rastreabilidade.md) vincula os nove testes aos casos manuais ou aos requisitos funcionais.

### 1. Pré-requisitos por sistema

- **Windows (PowerShell nativo).** Instale Git para Windows e Python 3.10 ou superior com o comando `py` disponível. Instale e abra o Docker Desktop pelo menu Iniciar. Aguarde o motor iniciar no modo de contêineres Linux. Mesmo que o Docker Desktop use WSL 2 internamente, use o PowerShell do Windows para todos os passos deste guia. [Git para Windows](https://git-scm.com/install/windows), [Python para Windows](https://www.python.org/downloads/windows/), [Docker Desktop para Windows](https://docs.docker.com/desktop/setup/install/windows-install/).
- **macOS (Terminal/zsh).** Instale Git e Python 3.10 ou superior. Em ** → Sobre Este Mac**, confira se a máquina tem chip Apple (Apple Silicon) ou processador Intel. Baixe o instalador correspondente do Docker Desktop, abra o aplicativo em **Aplicativos** e aguarde o motor iniciar. [Git para macOS](https://git-scm.com/install/mac), [Python para macOS](https://www.python.org/downloads/macos/), [Docker Desktop para macOS](https://docs.docker.com/desktop/setup/install/mac-install/).
- **Ubuntu (Bash).** Se necessário, rode `sudo apt update` e `sudo apt install git python3 python3-venv`. Use Python 3.10 ou superior e Docker Engine com o plugin Compose. A conta usada no terminal precisa ter acesso ao Docker. [Instalação do Docker Engine no Ubuntu](https://docs.docker.com/engine/install/ubuntu/), [acesso ao Docker no Linux](https://docs.docker.com/engine/install/linux-postinstall/).
- **Todos os sistemas.** Instale Google Chrome ou Chromium para os testes de interface. Abra `chrome://version` no navegador para conferir a versão. A primeira instalação precisa de acesso à internet para baixar as imagens Docker, as dependências e, se necessário, o ChromeDriver. [Download do Google Chrome](https://www.google.com/chrome/).

No terminal escolhido, confirme que Git e Docker respondem. Use Compose v2 ou posterior com suporte a `up --wait`.

```text
git --version
docker compose version
docker info
```

### 2. Clonar e preparar o Python

**Windows — PowerShell nativo**

```powershell
py -3 --version
git clone --branch entrega-uea-testes-funcionais https://github.com/LucasLimaCarioca/UEA_manga_reader.git
Set-Location UEA_manga_reader
py -3 -m venv .venv-test
.\.venv-test\Scripts\python.exe -m pip install -r tests/requirements.txt
```

**macOS — Terminal/zsh ou Ubuntu — Bash**

```bash
python3 --version
git clone --branch entrega-uea-testes-funcionais https://github.com/LucasLimaCarioca/UEA_manga_reader.git
cd UEA_manga_reader
python3 -m venv .venv-test
.venv-test/bin/python -m pip install -r tests/requirements.txt
```

Os comandos usam o Python do ambiente virtual diretamente. A ativação e a alteração da política de execução do PowerShell são dispensadas.

### 3. Subir a aplicação e executar os testes

Na raiz do clone, rode o mesmo comando no PowerShell, no zsh ou no Bash e aguarde o Compose indicar que os serviços estão saudáveis.

```text
docker compose -p hanabira-uea-funcional -f tests/compose.yml up --build --wait --wait-timeout 120
```

A interface fica na porta **13000** (`http://localhost:13000`) e a API na **15000** (`http://localhost:15000`). O Compose monta automaticamente o capítulo sintético de `tests/fixtures` e usa `config.py.example`. Os testes dispensam mangá externo e chaves de API. [Capítulo sintético](tests/fixtures).

**Windows — PowerShell nativo**

```powershell
New-Item -ItemType Directory -Path evidencias -Force | Out-Null
.\.venv-test\Scripts\python.exe -m pytest -v tests/api --junitxml=evidencias/api.xml
.\.venv-test\Scripts\python.exe -m pytest -v tests/ui --junitxml=evidencias/ui.xml
```

**macOS — Terminal/zsh ou Ubuntu — Bash**

```bash
mkdir -p evidencias
.venv-test/bin/python -m pytest -v tests/api --junitxml=evidencias/api.xml
.venv-test/bin/python -m pytest -v tests/ui --junitxml=evidencias/ui.xml
```

A primeira suíte executa **6 testes de API**. A segunda executa **3 testes de interface** com Selenium em modo headless. Os comandos podem ser repetidos com o Compose em execução. Abra os relatórios da sua rodada em `evidencias/`, na raiz do clone, com um navegador ou editor de texto. [api.xml](evidencias/api.xml), [ui.xml](evidencias/ui.xml).

O roteiro Bash foi executado em um clone limpo no Zorin OS 18.2 (base Ubuntu), com Python 3.12.3. Para Windows e macOS, o guia fornece os comandos dos terminais nativos.

### 4. Encerrar o ambiente e resolver problemas comuns

Na raiz do clone, execute o comando abaixo em qualquer um dos três terminais. Ele encerra os contêineres do projeto `hanabira-uea-funcional`. A opção `--volumes` também apaga o banco e a biblioteca importada **do projeto de teste**. Os XML estão no clone e continuam disponíveis em `evidencias/`.

```text
docker compose -p hanabira-uea-funcional -f tests/compose.yml down --volumes
```

- **Docker desligado.** Se `docker info` falhar, abra o Docker Desktop no Windows ou macOS. No Ubuntu com Docker Engine, inicie o serviço com `sudo systemctl start docker`. Rode `docker info` novamente antes de subir o Compose.
- **Portas ocupadas.** Libere as portas `13000` e `15000`, encerrando o serviço ou contêiner que as estiver usando, e repita a inicialização. As URLs dos testes usam essas portas.
- **Chrome ou ChromeDriver não encontrado.** O Selenium Manager tenta localizar o navegador e obter um driver compatível. Se precisar indicar algum executável manualmente, rode as atribuições correspondentes abaixo antes da suíte de interface. Substitua os caminhos de exemplo pelos reais. Consulte o caminho do navegador em `chrome://version` e use um ChromeDriver compatível com a versão instalada. [Selenium Manager](https://www.selenium.dev/documentation/selenium_manager/), [ChromeDriver](https://developer.chrome.com/docs/chromedriver/downloads/version-selection/).

**PowerShell**

```powershell
$env:HANABIRA_CHROME_BINARY = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
$env:HANABIRA_CHROMEDRIVER = 'C:\Ferramentas\chromedriver.exe'
```

**Terminal/zsh no macOS**

```zsh
export HANABIRA_CHROME_BINARY='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
export HANABIRA_CHROMEDRIVER="$HOME/Downloads/chromedriver"
```

**Bash no Ubuntu**

```bash
export HANABIRA_CHROME_BINARY=/usr/bin/google-chrome
export HANABIRA_CHROMEDRIVER="$HOME/Downloads/chromedriver"
```

# Mokuro Reader Enhanced

A self-hosted, mokuro-based manga reader with enhanced features for Japanese language learners. Developed by [hanabira.org](https://hanabira.org).

**⚠️ Experimental Release:** This is an early version intended for early adopters. The application may contain bugs and incomplete features. Use at your own risk and expect potential issues.

**License:** MIT

**Legal Notice:** This application is designed for use with legally obtained manga only. Users are responsible for ensuring they have the legal right to use any manga content with this reader. Legal manga sources include [BookWalker.jp](https://bookwalker.jp/), physical books, and other authorized distributors.

## About

This reader uses [Mokuro](https://github.com/kha-white/mokuro) OCR manga files to provide an enhanced reading experience with features like text extraction, dictionary lookups, and SRS flashcards. 

**Important:** This is a self-hosted application that requires Docker to run. You need to prepare your manga files with Mokuro first (see [Mokuro's documentation](https://github.com/kha-white/mokuro) for OCR processing), then use this reader to view them.

## Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/tristcoil/hanabira.org_manga_reader.git
   cd hanabira.org_manga_reader
   ```

2. **Configure the application (to setup your DEEPL and OpenAI API keys for translations, you can leave they keys empty, the config just needs to exist)**
   ```bash
   cp config.py.example config.py
   ```

3. **Build and run with Docker**
   ```bash
   docker compose build
   docker compose up
   ```

4. **Access the application**
   - Frontend: http://localhost:3000 (use web browser)
   - Backend API: http://localhost:5000

## Importing Mokuro Files

Before you can read manga in the application, you need to import your Mokuro-processed files into the correct directory structure.

### File Organization

The application uses a `host-data` directory as a protective mechanism - the container only has access to this directory, preventing the reader from accessing your entire system.

**Important:** Place all your Mokuro files in the `host-data/manga-library` directory.

### Directory Structure Example

```
user@user-VM:hanabira.org_manga_reader$ tree host-data/
host-data/
├── backend-data
│   └── images
├── logs
└── manga-library
    └── ruri_rocks_vol1
        ├── _ocr
        │   └── ruri_rocks_ch_1
        │       ├── rr_01.json
        │       ├── rr_02.json
        ├── ruri_rocks_ch_1
        │   ├── rr_01.png
        │   ├── rr_02.png
        ├── ruri_rocks_ch_1.html
        └── ruri_rocks_ch_1.mokuro

9 directories, 42 files
user@user-VM:hanabira.org_manga_reader$ 
```

### Steps to Import

1. **Copy your Mokuro files** to `host-data/manga-library/[your-series-name]/`
   - Include the `.html` file (generated by Mokuro)
   - Include the `.mokuro` file
   - Include the image directory (containing PNG/JPG files)
   - Include the `_ocr` directory (containing JSON files)

2. **Add the series in the application:**
   - Go to **Library** → **Add Series** → **Add Chapter**
   - Click **Browse Mounted Files**
   - Navigate to your series folder
   - Select the `.html` file generated by Mokuro

The application will then be able to read your manga with full OCR text support, dictionary lookups, and flashcard functionality.

## Screenshots

*Screenshots feature manga from [Ruri Rocks](https://bookwalker.jp/dee6c149f1-70c6-4580-8c7d-08949bee4758/) - available legally on BookWalker.jp*

### Landing Page
![Main Page](pictures/main_page.png)
*Clean landing page with theme toggle and quick access to library and flashcards*

### Library View
![Library](pictures/library.png)
*Organize and browse your manga collection with series and chapter management*

### Reading Interface
![Reading Panels](pictures/panels.png)
*Immersive reading experience with text sidebar for translations and dictionary lookups*

![Narrow Panels](pictures/narrow_panels.png)
*Adaptive layout that works beautifully with different manga formats*

### Flashcard System
![Flashcards](pictures/flashcards.png)
*Built-in SRS flashcard system for vocabulary learning while reading*

## Features

- **Split Layout**: Mokuro viewer (70%) + Text sidebar (30%)
- **Real-time Text Display**: Shows Japanese text when hovering over manga text
- **Click History**: Keep track of clicked text for easy reference
- **Copy to Clipboard**: One-click copying of Japanese text
- **Responsive Design**: Toggle sidebar visibility with button or 'S' key
- **Japanese Font Support**: Proper rendering of Japanese characters

## How to Use

1. **Hover**: Move your mouse over Japanese text in the manga to see it in the sidebar
2. **Click**: Click on text to add it to your history for later reference
3. **Copy**: Use the copy button to copy text to clipboard
4. **Toggle Sidebar**: Click the toggle button or press 'S' to show/hide the sidebar
5. **Clear History**: Use the clear button to remove all saved text entries

## Controls

- **Mouse Hover**: Display text temporarily
- **Mouse Click**: Save text to history
- **'S' Key**: Toggle sidebar visibility
- **Copy Buttons**: Copy individual text entries to clipboard

## Installation & Setup

1. Copy your mokuro files (`*.html`, images, `_ocr` folder) to the `public/` directory
2. Install dependencies: `npm install`
3. Start development server: `npm run dev`
4. Open http://localhost:3000 in your browser

## Technical Details

This application uses:
- **Next.js 15**: Modern React framework with TypeScript support
- **Tailwind CSS**: Utility-first CSS framework for styling
- **PostMessage API**: Communication between mokuro iframe and React app
- **Google Fonts**: Noto Sans JP for proper Japanese text rendering

### Data & Persistence Architecture

The frontend is now an **API-only client**. All persistence that previously happened via `localStorage` has been removed. The `ContentManager` in `src/lib/content.ts` acts strictly as a thin async facade over backend endpoints (or stubs where backend features are not yet implemented). Current status:

- Series, chapters, bookmarks: retrieved via async methods (ready for backend wiring)
- Reading progress, sessions, analytics: placeholder implementations returning defaults and logging a warning
- Import/export & SRS features: reserved for future backend implementations

This design ensures no silent divergence between frontend state and backend truth. When a real endpoint is implemented, only the corresponding method in `ContentManager` needs updating.

### Adding Backend Integrations

1. Implement the endpoint in the backend service
2. Update the matching method in `ContentManager`
3. (Optional) Add lightweight integration tests once testing framework is adopted

Until endpoints exist, UI components handle missing data gracefully (loading states, zeroed stats). 

## File Structure

```
src/
├── app/
│   ├── page.tsx          # Main page component
│   ├── layout.tsx        # Root layout with metadata
│   └── globals.css       # Global styles and Japanese fonts
├── components/
│   ├── MainLayout.tsx    # Main layout with sidebar toggle
│   ├── MokuroViewer.tsx  # Iframe wrapper for mokuro HTML
│   └── TextSidebar.tsx   # Sidebar component for text display
└── public/
    ├── test.html         # Modified mokuro HTML file
    ├── test/             # Manga images
    └── _ocr/             # OCR data files
```

## Customization

You can customize the appearance by modifying:
- Sidebar width in `MainLayout.tsx`
- Colors and fonts in `globals.css`
- Text display behavior in `TextSidebar.tsx`

## Getting Started

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

## License

This project enhances the original mokuro functionality. Please respect the original mokuro project's license terms.

## SRS Diagnostics & Analytics

To troubleshoot spaced repetition issues (e.g., a reviewed card still appearing as due), use the backend diagnostics script.

Run from repository root:

```bash
python backend/scripts/srs_diagnostics.py --api http://localhost:5000 --db-path backend/data/flashcards.db
```

Reports include:
- Interval / ease / repetition distributions
- Recomputed due cards (DB) vs `/srs/due` endpoint
- Orphan review rows (no matching flashcard)
- Stale rows (last_review > next_review) or negative intervals
- Ease factor out-of-bounds
- Recent review sample (top 10 by last_review)
- Summary with critical errors (non‑zero exit) and warnings

Workflow suggestion:
1. Run diagnostics (baseline)
2. Perform a review in the UI
3. Re-run diagnostics; the reviewed card should drop out of due (unless marked Again)
4. Investigate discrepancies: if only API shows it, inspect backend upsert timing/cache

Integrate into CI by failing the build if critical errors are reported.

# Vision File Name: Automatic Image Tagger & Renamer

[![GitHub Repo](https://img.shields.io/badge/GitHub-vision--file--name-blue?logo=github)](https://github.com/rogu3bear/vision-file-name)

**Version:** v0.2.0

---

## Overview

**vision-file-name** is a beautifully designed command-line tool that scans directories for images, sends them to an OpenAI-compatible vision model API (e.g., LMStudio), generates concise descriptive keywords, and renames the image files accordingly.

✨ **Features a stunning, modern CLI interface with animated progress bars, colorful panels, and real-time feedback!**

This streamlines image organization, searchability, and dataset preparation with an exceptional user experience.

---

## Features

### 🎨 Beautiful User Interface
- **Animated ASCII Art Banner:** Eye-catching startup sequence with gradient colors
- **Real-Time Progress Visualization:** Animated progress bars with spinners, percentages, and time estimates
- **Color-Coded Feedback:** Intuitive green/yellow/red status indicators
- **Interactive Configuration Panels:** Beautiful tables showing all settings at a glance
- **Live Processing Dashboard:** Watch files being processed in real-time
- **Success Animations:** Celebratory completion sequences

### 🚀 Core Functionality
- **Recursive Directory Scanning:** Processes all images in a target directory and its subdirectories
- **Flexible Image Format Support:** Handles PNG, JPG, JPEG, WEBP, and GIF files
- **OpenAI-Compatible API Integration:** Works with local or remote vision models (e.g., LMStudio, OpenAI API)
- **Configurable Prompts & Naming Schemes:** Choose how files are renamed and how keywords are generated
- **Dry-Run & Verbose Modes:** Preview changes and get detailed logs before making modifications
- **Robust Error Handling:** Skips problematic files, avoids overwrites, and provides clear error messages

### ⚙️ Configuration & Management
- **Interactive or Scriptable:** Use interactively (with path completion) or fully via CLI arguments
- **Configuration File Support:** Use `.env` files to set default configurations
- **File Logging:** Optional detailed logging to file with timestamps
- **Version Tracking:** Built-in version information accessible via `--version` flag
- **Test Suite:** Comprehensive unit tests for core functionality

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/rogu3bear/vision-file-name.git
cd vision-file-name
```

### 2. Create & Activate a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** This tool requires Rich (for beautiful UI), pyfiglet (for ASCII art), and other dependencies. All are listed in `requirements.txt`.

### 4. Start Your API Server
- Launch your OpenAI-compatible vision model server (e.g., LMStudio).
- Ensure the model is loaded and the API is accessible (default: `http://127.0.0.1:1234/v1`).

---

## Usage

Run the script from your terminal and enjoy the beautiful interactive experience:

```bash
python image_processor.py [OPTIONS] [-d <path_to_image_directory>]
```

### Visual Experience

When you run the tool, you'll see:
1. 🎨 **Animated Welcome Banner** - ASCII art with gradient colors
2. ⚡ **Startup Animation** - Loading sequence with visual effects
3. 📁 **Interactive Directory Selection** - If no path specified, with tab completion
4. ⚙️ **Configuration Review Panel** - Beautiful table of all settings
5. 🚀 **Real-Time Progress** - Animated progress bar showing current file, percentage, time remaining
6. 📊 **Summary Statistics** - Colorful table with processing results
7. ✨ **Completion Celebration** - Success animation when done

### Common Examples

- **Interactive directory selection:**
  ```bash
  python image_processor.py
  ```
- **Specify directory, dry run, verbose:**
  ```bash
  python image_processor.py -d ~/Pictures/Products --dry-run -v
  ```
- **Skip confirmation prompt:**
  ```bash
  python image_processor.py -d ./images -y
  ```

### Key Options

- `-d`, `--target-directory DIR`
  Directory to scan (prompts interactively if omitted).
- `--api-base-url URL`
  API server base URL (default: `http://127.0.0.1:1234/v1`). Can be set via `API_BASE_URL` env var.
- `--model MODEL_NAME`
  Model identifier (default: `llama-3.2-11b-vision-instruct`). Can be set via `MODEL` env var.
- `--temperature FLOAT`
  LLM temperature (default: 0.3). Can be set via `TEMPERATURE` env var.
- `--max-tokens INT`
  Max tokens for LLM response (default: 50). Can be set via `MAX_TOKENS` env var.
- `--prefix PREFIX`
  Prefix for renamed files (default: `IMGSCAN`). Can be set via `PREFIX` env var.
- `--naming-scheme {original_prefix_desc|prefix_desc|desc_only}`
  File naming style.
- `--skip-processed/--no-skip-processed`
  Skip files already processed (default: True).
- `--dry-run`
  Preview changes without renaming files.
- `-y`, `--yes`
  Skip confirmation prompt.
- `-v`, `--verbose`
  Enable detailed logging.
- `--log-file FILE`
  Write detailed logs to specified file (e.g., `processing.log`).
- `--version`
  Show version information and exit.
- `-h`, `--help`
  Show help and exit.

---

## Configuration & Customization

### Using Configuration Files

Create a `.env` file in the project directory to set default values:

```bash
# Copy the example file
cp .env.example .env

# Edit with your preferred settings
nano .env
```

Example `.env` contents:
```env
API_BASE_URL=http://127.0.0.1:1234/v1
MODEL=llama-3.2-11b-vision-instruct
TEMPERATURE=0.3
MAX_TOKENS=50
PREFIX=IMGSCAN
```

**Note:** Command-line arguments always override `.env` settings.

### API Server Configuration

- **API Server:**
  - Must be OpenAI-compatible (e.g., LMStudio, OpenAI API).
  - Ensure the model supports vision/image input.
- **Prompt Customization:**
  - The internal prompt is optimized for concise, underscored keywords.
  - For advanced use, modify the prompt in `image_processor.py`.

### Naming Schemes

- `original_prefix_desc`: `{orig}_{prefix}_{desc}.ext` (default)
- `prefix_desc`: `{prefix}_{desc}.ext`
- `desc_only`: `{desc}.ext` (cannot skip processed files reliably)

### Logging

Enable file logging to track processing details:

```bash
python image_processor.py -d ~/Pictures --log-file processing.log -v
```

Log files include:
- Timestamp for each operation
- Configuration settings
- Processing statistics
- Error details

---

## Troubleshooting

- **API Errors:**
  - Ensure your API server is running and accessible.
  - Check model compatibility and logs for errors (404, 500, timeouts).
- **File Not Renamed:**
  - Check for invalid characters in generated keywords.
  - Use `--dry-run` and `-v` to debug.
- **Processed Files Repeated:**
  - Ensure prefix and naming scheme are set correctly.

---

## Testing

Run the included test suite to verify functionality:

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
python -m pytest test_image_processor.py -v

# Or run with unittest
python test_image_processor.py
```

The test suite covers:
- Filename sanitization
- Processed file detection
- Image encoding
- Version information

---

## Contributing

Contributions are welcome! Please open issues or pull requests on [GitHub](https://github.com/rogu3bear/vision-file-name).

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## Links

- **GitHub Repository:** [https://github.com/rogu3bear/vision-file-name](https://github.com/rogu3bear/vision-file-name)
- **LMStudio:** [https://lmstudio.ai/](https://lmstudio.ai/)
- **OpenAI API Docs:** [https://platform.openai.com/docs/api-reference](https://platform.openai.com/docs/api-reference)

---

## Acknowledgements

- Built with [requests](https://docs.python-requests.org/), [Pillow](https://python-pillow.org/), [Rich](https://rich.readthedocs.io/), [pyfiglet](https://github.com/pwaller/pyfiglet), and [prompt_toolkit](https://python-prompt-toolkit.readthedocs.io/).
- Beautiful terminal UI powered by [Rich](https://github.com/Textualize/rich) - making the command line glamorous! 

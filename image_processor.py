import os
import base64
import requests
import re
from PIL import Image
import io
import argparse
import sys
import logging
import time
from datetime import datetime
from pathlib import Path
from prompt_toolkit import prompt
from prompt_toolkit.completion import PathCompleter
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeRemainingColumn, TimeElapsedColumn
from rich.table import Table
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from rich import box
from rich.prompt import Prompt, Confirm
from rich.align import Align
from rich.columns import Columns
from rich.markdown import Markdown
import pyfiglet

# --- Constants ---
__version__ = "0.2.0"

DEFAULT_API_BASE_URL = "http://127.0.0.1:1234/v1"
DEFAULT_MODEL = "llama-3.2-11b-vision-instruct"
DEFAULT_PREFIX = "IMGSCAN"
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

# Initialize Rich Console
console = Console()

# --- Helper Functions ---

def display_banner():
    """Display animated welcome banner with ASCII art."""
    # Clear screen
    console.clear()

    # Create ASCII art
    ascii_art = pyfiglet.figlet_format("Vision File", font="slant")
    ascii_art2 = pyfiglet.figlet_format("Name", font="slant")

    # Create gradient effect
    banner_text = Text()
    banner_text.append(ascii_art, style="bold cyan")
    banner_text.append(ascii_art2, style="bold magenta")

    # Display in panel
    banner_panel = Panel(
        Align.center(banner_text),
        box=box.DOUBLE_EDGE,
        style="bold blue",
        subtitle=f"[bold yellow]v{__version__}[/] | [italic]AI-Powered Image Organization[/]",
        subtitle_align="center"
    )

    console.print(banner_panel)
    console.print()

def display_welcome_animation():
    """Display animated welcome sequence."""
    messages = [
        ("🎨", "Initializing Vision AI System...", "cyan"),
        ("🔍", "Loading Image Recognition Models...", "magenta"),
        ("⚡", "Preparing Processing Pipeline...", "yellow"),
        ("✨", "Ready to Transform Your Images!", "green"),
    ]

    with console.status("[bold cyan]Starting up...", spinner="dots") as status:
        for emoji, msg, color in messages:
            status.update(f"[bold {color}]{emoji} {msg}")
            time.sleep(0.4)

    console.print()

def create_config_panel(args):
    """Create a beautiful configuration panel."""
    table = Table(
        show_header=True,
        header_style="bold cyan",
        box=box.ROUNDED,
        border_style="blue",
        title="[bold yellow]⚙️  Configuration[/]",
        title_style="bold yellow",
    )

    table.add_column("Setting", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")

    table.add_row("📁 Directory", str(args.target_directory))
    table.add_row("🌐 API URL", args.api_base_url)
    table.add_row("🤖 Model", args.model)
    table.add_row("🌡️  Temperature", f"{args.temperature}")
    table.add_row("🎯 Max Tokens", f"{args.max_tokens}")
    table.add_row("🏷️  Prefix", args.prefix or "[dim](none)[/]")
    table.add_row("📝 Naming Scheme", args.naming_scheme)
    table.add_row("⏭️  Skip Processed", "✅ Yes" if args.skip_processed else "❌ No")
    table.add_row("🧪 Dry Run", "✅ Yes" if args.dry_run else "❌ No")

    if args.log_file:
        table.add_row("📄 Log File", args.log_file)

    return Panel(table, box=box.DOUBLE, border_style="blue", padding=(1, 2))

def create_summary_table(total, success, failed, skipped_processed, skipped_type, skipped_hidden):
    """Create beautiful summary statistics table."""
    table = Table(
        show_header=True,
        header_style="bold cyan",
        box=box.DOUBLE_EDGE,
        border_style="green",
        title="[bold green]📊 Processing Summary[/]",
        title_style="bold green",
    )

    table.add_column("Category", style="cyan", no_wrap=True)
    table.add_column("Count", justify="right", style="bold magenta")
    table.add_column("Status", justify="center")

    table.add_row("✅ Processed Successfully", str(success), "🟢")
    if failed > 0:
        table.add_row("❌ Failed", str(failed), "🔴")
    table.add_row("⏭️  Already Processed", str(skipped_processed), "🟡")
    table.add_row("📄 Non-Image Files", str(skipped_type), "⚪")
    table.add_row("👻 Hidden Files", str(skipped_hidden), "⚪")
    table.add_row("[bold]📦 Total Found", str(total), "🔵")

    return table

def print_success(message):
    """Print success message with styling."""
    console.print(f"[bold green]✓[/] {message}")

def print_error(message):
    """Print error message with styling."""
    console.print(f"[bold red]✗[/] {message}", style="red")

def print_warning(message):
    """Print warning message with styling."""
    console.print(f"[bold yellow]⚠[/] {message}", style="yellow")

def print_info(message):
    """Print info message with styling."""
    console.print(f"[bold cyan]ℹ[/] {message}")

def setup_logging(log_file=None, verbose=False):
    """Setup logging configuration for file and console output."""
    logger = logging.getLogger('image_processor')
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Console handler (only for errors and warnings if log file is used)
    if log_file:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG if verbose else logging.INFO)
        file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger

def encode_image_to_base64(image_path):
    """Encodes an image file to base64."""
    try:
        with Image.open(image_path) as img:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            buffered = io.BytesIO()
            img.save(buffered, format="JPEG")
            img_byte = buffered.getvalue()
            return base64.b64encode(img_byte).decode('utf-8')
    except Exception as e:
        console.print(f"[red]✗ Error encoding image {os.path.basename(image_path)}: {e}[/]")
        return None

def sanitize_filename(text):
    """Removes or replaces characters that are invalid in filenames, keeping underscores."""
    # Replace common problematic separators potentially returned by LLM with underscores
    text = re.sub(r'[\s,;:-]+', '_', text)
    # Remove characters invalid in most filesystems
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    # Consolidate multiple underscores
    text = re.sub(r'_+', '_', text)
    # Remove leading/trailing underscores
    text = text.strip('_')
    # Limit length
    return text[:100]

# --- API Interaction ---

def call_vision_api(image_path, api_base_url, model, temperature, max_tokens, verbose=False):
    """Calls the LMStudio Vision API to get keyword descriptions."""
    base64_image = encode_image_to_base64(image_path)
    if not base64_image:
        return None

    chat_completions_endpoint = f"{api_base_url}/chat/completions"
    headers = {"Content-Type": "application/json"}

    # Role-play prompt for concise, underscored keywords
    user_message_text = (
        "You are a filename generator. Describe the image using only 6 keywords maximum, "
        "separated by underscores. Focus on the main subject. Ignore background and surface. "
        "Example: red_mug_steam_handle_ceramic"
    )

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
                    {"type": "text", "text": user_message_text}
                ]
            }
        ],
        "max_tokens": max_tokens,
        "temperature": temperature
    }

    if verbose:
         console.print(f"[dim]  → Calling API for {os.path.basename(image_path)}[/]")

    try:
        response = requests.post(chat_completions_endpoint, headers=headers, json=payload, timeout=60) # Added timeout
        response.raise_for_status()
        response_json = response.json()

        if 'choices' in response_json and len(response_json['choices']) > 0:
            message = response_json['choices'][0].get('message', {})
            content = message.get('content')
            if content:
                if verbose:
                    console.print(f"[dim]  ← Response: {content.strip()[:100]}...[/]")
                return content.strip()
            else:
                console.print(f"[yellow]⚠ Warning: 'content' not found in response[/]")
                return None
        else:
            console.print(f"[yellow]⚠ Warning: 'choices' not found in response[/]")
            return None

    except requests.exceptions.Timeout:
        console.print(f"[red]✗ Request timed out[/]")
        return None
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            console.print(f"[red]✗ API endpoint not found (404). Check server setup.[/]")
        else:
            console.print(f"[red]✗ API HTTP Error: {e}[/]")
        return None
    except requests.exceptions.RequestException as e:
        console.print(f"[red]✗ API Request Failed: {e}[/]")
        return None
    except Exception as e:
        console.print(f"[red]✗ Error processing response: {e}[/]")
        return None


# --- File Processing ---

def process_and_rename_file(filepath, target_dir, api_base_url, model, temperature, max_tokens, prefix, naming_scheme, dry_run, verbose):
    """Gets description from API and renames the file based on the chosen scheme."""
    filename = os.path.basename(filepath)

    description = call_vision_api(filepath, api_base_url, model, temperature, max_tokens, verbose)
    if not description:
        if verbose:
            console.print(f"[yellow]⚠ Skipping {filename} - no description[/]")
        return False, None

    sanitized_desc = sanitize_filename(description)
    if not sanitized_desc:
        if verbose:
            console.print(f"[yellow]⚠ Could not generate valid filename from: '{description}'[/]")
        return False, None

    original_filename = os.path.basename(filepath)
    original_name, ext = os.path.splitext(original_filename)

    # Construct new filename based on scheme
    if naming_scheme == 'original_prefix_desc':
        base_new_filename = f"{original_name}_{prefix}_{sanitized_desc}"
    elif naming_scheme == 'prefix_desc':
        base_new_filename = f"{prefix}_{sanitized_desc}"
    elif naming_scheme == 'desc_only':
        base_new_filename = sanitized_desc
    else:
        return False, None

    new_filename = f"{base_new_filename}{ext}"
    new_filepath = os.path.join(target_dir, new_filename)

    # Avoid overwriting files
    counter = 1
    while os.path.exists(new_filepath):
        new_filename = f"{base_new_filename}_{counter}{ext}"
        new_filepath = os.path.join(target_dir, new_filename)
        counter += 1
        if counter > 100:
            console.print(f"[red]✗ Could not find unique filename after 100 attempts[/]")
            return False, None

    # Perform rename or dry run
    if dry_run:
        if verbose:
            console.print(f"[cyan]🔍 Would rename: {original_filename} → {new_filename}[/]")
        return True, new_filename
    else:
        try:
            os.rename(filepath, new_filepath)
            return True, new_filename
        except OSError as e:
            console.print(f"[red]✗ Error renaming {original_filename}: {e}[/]")
            return False, None

def has_processed_marker(filename, prefix, naming_scheme):
    """Checks if a filename indicates it has already been processed based on the scheme."""
    if not prefix: # If no prefix is used, skipping isn't really possible based on prefix
        return False
        
    name, _ = os.path.splitext(filename)
    marker = f"_{prefix}_" # Used in original_prefix_desc

    if naming_scheme == 'original_prefix_desc':
        # Check if _{prefix}_ exists somewhere in the name part
        return marker in name
    elif naming_scheme == 'prefix_desc':
        # Check if the filename starts with the prefix and an underscore
        return name.startswith(f"{prefix}_")
    elif naming_scheme == 'desc_only':
        # Cannot reliably determine if 'desc_only' has been processed
        return False
    return False


def process_directory(directory_path, api_base_url, model, temperature, max_tokens, prefix, naming_scheme, skip_processed, dry_run, verbose, logger=None):
    """Walks through a directory and processes all supported image files with beautiful UI."""

    # --- Collect files first ---
    files_to_process = []
    files_skipped_type = 0
    files_skipped_hidden = 0
    files_skipped_processed = 0

    with console.status("[bold cyan]🔍 Scanning directories for images...", spinner="dots"):
        if logger:
            logger.info(f"Starting directory scan: {directory_path}")

        for root, dirs, files in os.walk(directory_path):
            # Skip hidden directories (like .venv, .git)
            dirs[:] = [d for d in dirs if not d.startswith('.')]

            for filename in files:
                if filename.startswith('.'):
                    files_skipped_hidden += 1
                    continue

                _, ext = os.path.splitext(filename)
                if ext.lower() not in SUPPORTED_EXTENSIONS:
                    files_skipped_type += 1
                    continue

                if skip_processed and has_processed_marker(filename, prefix, naming_scheme):
                    files_skipped_processed += 1
                    continue

                files_to_process.append((os.path.join(root, filename), root))

    total_files = len(files_to_process)

    # Display scan results
    console.print()
    scan_table = Table(show_header=False, box=box.SIMPLE, border_style="cyan")
    scan_table.add_column("", style="cyan")
    scan_table.add_column("", justify="right", style="bold magenta")

    scan_table.add_row("📁 Images Found", str(total_files))
    scan_table.add_row("⏭️  Already Processed", str(files_skipped_processed))
    scan_table.add_row("📄 Non-Image Files", str(files_skipped_type))
    scan_table.add_row("👻 Hidden Files", str(files_skipped_hidden))

    console.print(Panel(scan_table, title="[bold cyan]🔍 Scan Results[/]", border_style="cyan"))
    console.print()

    if total_files == 0:
        print_warning("No processable image files found!")
        if logger:
            logger.info(f"No processable files found. Skipped: {files_skipped_processed} processed, {files_skipped_type} non-image, {files_skipped_hidden} hidden")
        return

    if logger:
        logger.info(f"Found {total_files} files to process")
        logger.info(f"Skipped: {files_skipped_processed} processed, {files_skipped_type} non-image, {files_skipped_hidden} hidden")

    # --- Process files with beautiful progress bar ---
    processed_success_count = 0
    processed_fail_count = 0
    recent_files = []

    mode_text = "🧪 DRY RUN MODE" if dry_run else "🚀 PROCESSING"
    console.print(f"\n[bold {'yellow' if dry_run else 'green'}]{mode_text}[/]\n")

    with Progress(
        SpinnerColumn(spinner_name="dots"),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(complete_style="green", finished_style="bold green"),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TextColumn("•"),
        TextColumn("[cyan]{task.completed}/{task.total}"),
        TextColumn("•"),
        TimeElapsedColumn(),
        TextColumn("•"),
        TimeRemainingColumn(),
        console=console,
        expand=True
    ) as progress:

        task = progress.add_task("Processing images", total=total_files)

        for filepath, root_dir in files_to_process:
            filename = os.path.basename(filepath)
            progress.update(task, description=f"[bold blue]Processing: [cyan]{filename[:40]}...")

            try:
                success, new_name = process_and_rename_file(
                    filepath, root_dir, api_base_url, model, temperature, max_tokens,
                    prefix, naming_scheme, dry_run, verbose
                )

                if success:
                    processed_success_count += 1
                    if new_name:
                        recent_files.append((filename, new_name, "success"))
                        if len(recent_files) > 5:
                            recent_files.pop(0)
                else:
                    processed_fail_count += 1
                    recent_files.append((filename, None, "failed"))
                    if len(recent_files) > 5:
                        recent_files.pop(0)

            except Exception as e:
                console.print(f"[red]✗ Unhandled error: {e}[/]")
                processed_fail_count += 1

            progress.update(task, advance=1)

    # --- Beautiful Summary ---
    console.print()
    summary_table = create_summary_table(
        total_files,
        processed_success_count,
        processed_fail_count,
        files_skipped_processed,
        files_skipped_type,
        files_skipped_hidden
    )

    console.print(summary_table)
    console.print()

    # Success/Failure message
    if processed_fail_count == 0:
        print_success(f"All {processed_success_count} files processed successfully! 🎉")
    elif processed_success_count > 0:
        print_warning(f"Completed with {processed_success_count} successes and {processed_fail_count} failures")
    else:
        print_error(f"All {processed_fail_count} files failed to process")

    if logger:
        logger.info(f"Processing complete: {processed_success_count} successes, {processed_fail_count} failures (dry_run={dry_run})")


# --- Main Execution ---

if __name__ == "__main__":
    # Display beautiful banner
    display_banner()
    display_welcome_animation()

    # Load environment variables from .env file if it exists
    load_dotenv()

    parser_description = "Scan images, get keyword descriptions via API, and rename files."
    parser = argparse.ArgumentParser(
        description=parser_description,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    # Version argument
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    # Directory Argument (Now Optional)
    parser.add_argument("-d", "--target-directory",
                        help="(Optional) Root directory to process. If omitted, you will be prompted interactively.")

    # API Configuration (with environment variable fallbacks)
    parser.add_argument("--api-base-url",
                        default=os.getenv("API_BASE_URL", DEFAULT_API_BASE_URL),
                        help="Base URL of the OpenAI-compatible API (e.g., LM Studio). Can be set via API_BASE_URL env var.")
    parser.add_argument("--model",
                        default=os.getenv("MODEL", DEFAULT_MODEL),
                        help="Model name to use for API calls. Can be set via MODEL env var.")
    parser.add_argument("--temperature", type=float,
                        default=float(os.getenv("TEMPERATURE", "0.3")),
                        help="LLM temperature (creativity). Lower is more focused. Can be set via TEMPERATURE env var.")
    parser.add_argument("--max-tokens", type=int,
                        default=int(os.getenv("MAX_TOKENS", "50")),
                        help="Max tokens for LLM response. Keep low for keywords. Can be set via MAX_TOKENS env var.")

    # Renaming Configuration (with environment variable fallbacks)
    parser.add_argument("--prefix",
                        default=os.getenv("PREFIX", DEFAULT_PREFIX),
                        help="Prefix to use for marking processed files (e.g., 'IMGSCAN'). Set to empty string '' to disable prefix in relevant schemes. Can be set via PREFIX env var.")
    parser.add_argument("--naming-scheme", choices=['original_prefix_desc', 'prefix_desc', 'desc_only'],
                        default='original_prefix_desc',
                        help=("How to name renamed files: "
                              "'original_prefix_desc' ({orig}_{prefix}_{desc}.ext), "
                              "'prefix_desc' ({prefix}_{desc}.ext), "
                              "'desc_only' ({desc}.ext)"))

    # Behavior Configuration
    parser.add_argument("--skip-processed", action=argparse.BooleanOptionalAction, default=True,
                        help="Skip files that appear already processed based on prefix and naming scheme.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be renamed without actually changing files.")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Enable verbose output (show API calls, skipped files, etc.).")
    parser.add_argument("-y", "--yes", action="store_true",
                        help="Skip the final confirmation prompt before processing.") # Added -y flag
    parser.add_argument("--log-file", metavar="FILE",
                        help="Write detailed logs to specified file (e.g., processing.log).")

    args = parser.parse_args()

    # --- Setup Logging ---
    logger = None
    if args.log_file:
        logger = setup_logging(args.log_file, args.verbose)
        logger.info(f"=== Vision File Name v{__version__} - Session started ===")
        logger.info(f"Log file: {args.log_file}")

    # --- Get Target Directory ---
    if args.target_directory:
        target_directory_path = Path(args.target_directory).expanduser()
    else:
        console.print("[bold cyan]📁 Target Directory Selection[/]\n")
        print_info("No directory specified. Please select interactively.")
        console.print("[dim](Press Tab for path completion)[/]\n")

        path_completer = PathCompleter(only_directories=True, expanduser=True)
        try:
            selected_path_str = prompt(
                "📂 Enter target directory path: ",
                completer=path_completer,
                default=str(Path.home()) + '/',
                complete_while_typing=True,
                bottom_toolbar="Tab: Complete | Enter: Select"
            )
            target_directory_path = Path(selected_path_str).expanduser()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]⚠ Operation cancelled by user.[/]")
            sys.exit(0)

    # --- Validate Target Directory ---
    if not target_directory_path or not target_directory_path.is_dir():
         print_error(f"Target directory not found or invalid: {target_directory_path}")
         sys.exit(1)
    else:
        # Use the validated absolute path string
        args.target_directory = str(target_directory_path.resolve())
        print_success(f"Using directory: {args.target_directory}")

    console.print()

    # --- Validate other args ---
    if args.naming_scheme in ['original_prefix_desc', 'prefix_desc'] and not args.prefix:
         print_warning("Naming scheme uses a prefix, but --prefix is empty. Files might not be skippable if re-run.")

    if args.naming_scheme == 'desc_only' and args.skip_processed:
         print_warning("Cannot reliably skip processed files with 'desc_only' naming scheme. Disabling skip.")
         args.skip_processed = False

    if not args.skip_processed:
        print_warning("Running without skipping processed files. Files may be processed multiple times.")

    # --- Confirmation Prompt ---
    if not args.yes:
        console.print()
        config_panel = create_config_panel(args)
        console.print(config_panel)
        console.print()

        try:
            if not Confirm.ask("[bold cyan]Proceed with processing?[/]", default=False):
                console.print("\n[yellow]⚠ Operation cancelled by user.[/]")
                sys.exit(0)
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]⚠ Operation cancelled by user.[/]")
            sys.exit(0)

    console.print()

    # --- Call the main processing function ---
    if logger:
        logger.info(f"Configuration: api_url={args.api_base_url}, model={args.model}, temp={args.temperature}, max_tokens={args.max_tokens}")
        logger.info(f"Settings: prefix={args.prefix}, naming_scheme={args.naming_scheme}, skip_processed={args.skip_processed}, dry_run={args.dry_run}")

    process_directory(
        directory_path=args.target_directory,
        api_base_url=args.api_base_url,
        model=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        prefix=args.prefix,
        naming_scheme=args.naming_scheme,
        skip_processed=args.skip_processed,
        dry_run=args.dry_run,
        verbose=args.verbose,
        logger=logger
    )

    # --- Completion Animation ---
    console.print()
    console.print(Panel(
        Align.center(Text("✨ Processing Complete! ✨", style="bold green")),
        box=box.DOUBLE,
        style="green",
        padding=(1, 10)
    ))
    console.print()

    if not dry_run:
        print_info("Your images have been organized and renamed!")
    else:
        print_info("Dry run complete. No files were modified.")
    if logger:
        logger.info("=== Session completed ===") 
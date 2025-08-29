"""Command Line Interface for OCCT RAG System."""

import logging
import os
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import track

# Add current directory to Python path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from src.config.settings import OCCTRAGSettings  # noqa: E402
from src.data.discovery import DocumentDiscovery, FileFilter  # noqa: E402
from src.data.repository import OCCTRepository  # noqa: E402

console = Console()
logger = logging.getLogger(__name__)


@click.group()
@click.option(
    "--config-file",
    default=None,
    help="Path to configuration file",
    type=click.Path(exists=True, path_type=Path),
)
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
@click.option("--quiet", "-q", is_flag=True, help="Suppress output except errors")
@click.pass_context
def cli(ctx: click.Context, config_file: Optional[Path], verbose: bool, quiet: bool):
    """OCCT RAG System - Local documentation and code query system."""
    # Ensure context object exists
    ctx.ensure_object(dict)

    # Set up logging level
    if verbose:
        log_level = logging.DEBUG
    elif quiet:
        log_level = logging.ERROR
    else:
        log_level = logging.INFO

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Load configuration
    try:
        if config_file:
            # Custom config file handling would go here
            settings = OCCTRAGSettings()
        else:
            settings = OCCTRAGSettings()
        ctx.obj["settings"] = settings
    except Exception as e:
        console.print(f"[red]Error loading configuration: {e}[/red]")
        sys.exit(1)

    if not quiet:
        console.print(
            Panel.fit(
                "🚀 OCCT RAG System",
                subtitle="Local OCCT Documentation & Code Query System",
                border_style="bright_blue",
            )
        )


@cli.command()
@click.argument("repo_path", type=click.Path(path_type=Path))
@click.option(
    "--url",
    default="https://github.com/Open-Cascade-SAS/OCCT.git",
    help="Repository URL to clone",
)
@click.option("--force", is_flag=True, help="Force re-clone if repository exists")
@click.pass_context
def setup(ctx: click.Context, repo_path: Path, url: str, force: bool):
    """Set up OCCT repository by cloning from GitHub."""
    console.print("[bold blue]Setting up OCCT repository...[/bold blue]")
    console.print(f"Repository URL: {url}")
    console.print(f"Local path: {repo_path}")

    try:
        repo = OCCTRepository(repo_path)

        if repo_path.exists() and not force:
            if repo.is_repo_valid():
                console.print("[green]✓ Repository already exists and is valid[/green]")
                return
            elif not force:
                console.print(
                    "[yellow]Repository path exists but is not valid. Use --force to re-clone.[/yellow]"
                )
                return

        with console.status("[bold green]Cloning repository..."):
            repo.clone_repository(url)

        console.print("[green]✓ Repository setup completed successfully![/green]")

        # Show repository info
        if repo.is_repo_valid():
            info = repo.get_repo_info()
            console.print(f"Current branch: {info.current_branch}")
            console.print(f"Current commit: {info.current_commit[:8]}")

            file_counts = repo.get_file_count()
            console.print(f"Total files: {file_counts.get('total', 0)}")
            console.print(f"Header files: {file_counts.get('headers', 0)}")
            console.print(f"Source files: {file_counts.get('sources', 0)}")

    except Exception as e:
        console.print(f"[red]Error setting up repository: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("repo_path", type=click.Path(exists=True, path_type=Path))
@click.pass_context
def update(ctx: click.Context, repo_path: Path):
    """Update OCCT repository to latest version."""
    console.print("[bold blue]Updating OCCT repository...[/bold blue]")

    try:
        repo = OCCTRepository(repo_path)

        if not repo.is_repo_valid():
            console.print("[red]Invalid repository path[/red]")
            sys.exit(1)

        with console.status("[bold green]Updating repository..."):
            repo.update_repository()

        console.print("[green]✓ Repository updated successfully![/green]")

        # Show updated info
        info = repo.get_repo_info()
        console.print(f"Current branch: {info.current_branch}")
        console.print(f"Current commit: {info.current_commit[:8]}")

    except Exception as e:
        console.print(f"[red]Error updating repository: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("repo_path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--file-types",
    default="h,hxx,cpp,cxx,md,rst,txt",
    help="Comma-separated list of file extensions to include",
)
@click.option(
    "--max-size",
    default=1024 * 1024,  # 1MB
    help="Maximum file size in bytes",
)
@click.option(
    "--output-format",
    type=click.Choice(["simple", "detailed", "json"]),
    default="simple",
    help="Output format",
)
@click.pass_context
def discover(
    ctx: click.Context,
    repo_path: Path,
    file_types: str,
    max_size: int,
    output_format: str,
):
    """Discover and analyze documents in OCCT repository."""
    console.print(f"[bold blue]Discovering documents in {repo_path}...[/bold blue]")

    try:
        # Parse file extensions
        extensions = {f".{ext.strip()}" for ext in file_types.split(",")}

        # Create file filter
        file_filter = FileFilter(
            include_patterns=["*"],
            exclude_patterns=["**/build/**", "**/CMakeFiles/**"],
            max_file_size=max_size,
            allowed_extensions=extensions,
            min_file_size=1,
        )

        # Create discovery instance
        discovery = DocumentDiscovery(repo_path, file_filter)

        # Discover documents with progress
        console.print("Scanning repository...")
        documents = []
        for doc in track(
            discovery.discover_documents(),
            description="Discovering documents...",
            console=console,
        ):
            documents.append(doc)

        # Get statistics
        stats = discovery.get_discovery_stats()
        files_by_type = discovery.get_files_by_type()

        # Display results
        if output_format == "simple":
            console.print("\n[green]✓ Discovery completed![/green]")
            console.print(f"Found {len(documents)} documents")
            console.print(f"Total files scanned: {stats.get('total', 0)}")
            console.print(f"Files processed: {stats.get('processed', 0)}")
            console.print(f"Files skipped: {stats.get('skipped', 0)}")

        elif output_format == "detailed":
            console.print("\n[green]✓ Discovery completed![/green]")
            console.print("\n[bold]Statistics:[/bold]")
            for key, value in stats.items():
                console.print(f"  {key}: {value}")

            console.print("\n[bold]Files by type:[/bold]")
            for doc_type, files in files_by_type.items():
                console.print(f"  {doc_type.value}: {len(files)} files")
                if len(files) <= 5:
                    for file_path in files:
                        console.print(f"    - {file_path.relative_to(repo_path)}")
                else:
                    for file_path in files[:3]:
                        console.print(f"    - {file_path.relative_to(repo_path)}")
                    console.print(f"    ... and {len(files) - 3} more")

        elif output_format == "json":
            import json

            result = {
                "statistics": stats,
                "files_by_type": {
                    doc_type.value: [str(f.relative_to(repo_path)) for f in files]
                    for doc_type, files in files_by_type.items()
                },
                "total_documents": len(documents),
            }
            console.print(json.dumps(result, indent=2))

    except Exception as e:
        console.print(f"[red]Error during discovery: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("repo_path", type=click.Path(exists=True, path_type=Path))
@click.pass_context
def info(ctx: click.Context, repo_path: Path):
    """Show repository information and statistics."""
    console.print("[bold blue]Repository Information[/bold blue]")

    try:
        repo = OCCTRepository(repo_path)

        if not repo.is_repo_valid():
            console.print("[red]Invalid repository path[/red]")
            sys.exit(1)

        # Get repository info
        info = repo.get_repo_info()
        file_counts = repo.get_file_count()
        repo_size = repo.get_repository_size()

        # Display information
        console.print("\n[bold]Repository Details:[/bold]")
        console.print(f"  Path: {info.local_path}")
        console.print(f"  URL: {info.url}")
        console.print(f"  Current branch: {info.current_branch}")
        console.print(f"  Current commit: {info.current_commit}")
        console.print(f"  Valid: {info.is_valid}")

        console.print("\n[bold]File Statistics:[/bold]")
        for category, count in file_counts.items():
            console.print(f"  {category.capitalize()}: {count}")

        console.print("\n[bold]Repository Size:[/bold]")
        size_mb = repo_size / (1024 * 1024)
        console.print(f"  {size_mb:.1f} MB ({repo_size:,} bytes)")

    except Exception as e:
        console.print(f"[red]Error getting repository info: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.pass_context
def demo(ctx: click.Context):
    """Run a demonstration of the OCCT RAG system capabilities."""
    from demo import main as demo_main

    console.print("[bold blue]Running OCCT RAG System demo...[/bold blue]")
    try:
        demo_main()
    except Exception as e:
        console.print(f"[red]Error running demo: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.pass_context
def config(ctx: click.Context):
    """Show current configuration settings."""
    settings = ctx.obj["settings"]

    console.print("[bold blue]Current Configuration[/bold blue]")
    console.print("\n[bold]Paths:[/bold]")
    console.print(f"  Project root: {settings.project_root}")
    console.print(f"  OCCT repo path: {settings.occt_repo_path}")
    console.print(f"  Vector DB path: {settings.vector_db_path}")
    console.print(f"  Cache directory: {settings.cache_dir}")

    console.print("\n[bold]Model Settings:[/bold]")
    console.print(f"  Embedding model: {settings.embedding_model}")
    console.print(f"  LLM model: {settings.llm_model}")
    console.print(f"  Ollama URL: {settings.ollama_base_url}")

    console.print("\n[bold]Processing:[/bold]")
    console.print(f"  Chunk size: {settings.chunk_size}")
    console.print(f"  Chunk overlap: {settings.chunk_overlap}")
    console.print(f"  Batch size: {settings.batch_size}")

    console.print("\n[bold]Query Settings:[/bold]")
    console.print(f"  Max context length: {settings.max_context_length}")
    console.print(f"  Default k: {settings.default_k}")
    console.print(f"  Similarity threshold: {settings.similarity_threshold}")


if __name__ == "__main__":
    cli()

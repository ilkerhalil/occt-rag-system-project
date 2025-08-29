"""Progress tracking utilities for long-running operations."""

import logging
import time
from contextlib import contextmanager
from typing import Any, Dict, Optional

from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskID, TextColumn, TimeRemainingColumn

logger = logging.getLogger(__name__)


class ProgressTracker:
    """Unified progress tracking for long operations with rich console output."""

    def __init__(self, console_output: bool = True, description: str = "Processing"):
        """Initialize progress tracker.

        Args:
            console_output: Whether to show console progress
            description: Default description for operations
        """
        self.console_output = console_output
        self.description = description
        self.console = Console() if console_output else None
        self.progress: Optional[Progress] = None
        self.tasks: Dict[str, TaskID] = {}
        self._start_times: Dict[str, float] = {}

    def __enter__(self):
        """Enter context manager."""
        if self.console_output:
            self.progress = Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeRemainingColumn(),
                console=self.console,
            )
            self.progress.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context manager."""
        if self.progress:
            self.progress.__exit__(exc_type, exc_val, exc_tb)
            self.progress = None

    def start_task(
        self, name: str, total: Optional[int] = None, description: Optional[str] = None
    ) -> str:
        """Start a new progress task.

        Args:
            name: Unique task name
            total: Total number of items to process
            description: Task description

        Returns:
            Task name for reference
        """
        if self.progress is None and self.console_output:
            raise RuntimeError("ProgressTracker must be used as context manager")

        task_description = description or f"{self.description} {name}"

        if self.progress:
            task_id = self.progress.add_task(task_description, total=total)
            self.tasks[name] = task_id

        self._start_times[name] = time.time()

        logger.debug(f"Started task '{name}' with total={total}")
        return name

    def update_task(
        self,
        task_name: str,
        advance: int = 1,
        description: Optional[str] = None,
        **kwargs,
    ) -> None:
        """Update task progress.

        Args:
            task_name: Name of the task to update
            advance: Number of items to advance
            description: Updated description
            **kwargs: Additional progress arguments
        """
        if task_name not in self.tasks:
            logger.warning(f"Unknown task: {task_name}")
            return

        if self.progress:
            update_kwargs = {"advance": advance}
            if description:
                update_kwargs["description"] = description
            update_kwargs.update(kwargs)

            self.progress.update(self.tasks[task_name], **update_kwargs)

    def set_task_total(self, task_name: str, total: int) -> None:
        """Set or update the total for a task.

        Args:
            task_name: Name of the task
            total: New total value
        """
        if task_name not in self.tasks:
            logger.warning(f"Unknown task: {task_name}")
            return

        if self.progress:
            self.progress.update(self.tasks[task_name], total=total)

    def finish_task(self, task_name: str, description: Optional[str] = None) -> float:
        """Mark task as completed and return elapsed time.

        Args:
            task_name: Name of the task to finish
            description: Final description

        Returns:
            Elapsed time in seconds
        """
        if task_name not in self.tasks:
            logger.warning(f"Unknown task: {task_name}")
            return 0.0

        elapsed_time = time.time() - self._start_times.get(task_name, time.time())

        if self.progress:
            final_desc = description or f"Completed {task_name}"
            self.progress.update(
                self.tasks[task_name], description=final_desc, completed=True
            )

        logger.debug(f"Finished task '{task_name}' in {elapsed_time:.2f}s")
        return elapsed_time

    def get_task_progress(self, task_name: str) -> Dict[str, Any]:
        """Get current progress information for a task.

        Args:
            task_name: Name of the task

        Returns:
            Dictionary with progress information
        """
        if task_name not in self.tasks or not self.progress:
            return {}

        task = self.progress.tasks[self.tasks[task_name]]
        elapsed = time.time() - self._start_times.get(task_name, time.time())

        return {
            "completed": task.completed,
            "total": task.total,
            "percentage": (task.completed / task.total * 100) if task.total else 0,
            "elapsed_time": elapsed,
            "description": task.description,
        }


@contextmanager
def progress_tracker(console_output: bool = True, description: str = "Processing"):
    """Context manager for creating a progress tracker.

    Args:
        console_output: Whether to show console progress
        description: Default description for operations

    Yields:
        ProgressTracker instance
    """
    tracker = ProgressTracker(console_output, description)
    with tracker:
        yield tracker


class BatchProgressTracker:
    """Progress tracker for batch operations."""

    def __init__(self, batch_size: int, total_items: int, console_output: bool = True):
        """Initialize batch progress tracker.

        Args:
            batch_size: Size of each batch
            total_items: Total number of items to process
            console_output: Whether to show console progress
        """
        self.batch_size = batch_size
        self.total_items = total_items
        self.total_batches = (total_items + batch_size - 1) // batch_size
        self.console_output = console_output
        self.processed_items = 0
        self.processed_batches = 0

    def __enter__(self):
        """Enter context manager."""
        self.tracker = ProgressTracker(self.console_output, "Batch processing")
        self.tracker.__enter__()

        self.batch_task = self.tracker.start_task(
            "batches", self.total_batches, f"Processing {self.total_batches} batches"
        )

        self.item_task = self.tracker.start_task(
            "items", self.total_items, f"Processing {self.total_items} items"
        )

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context manager."""
        if hasattr(self, "tracker"):
            self.tracker.__exit__(exc_type, exc_val, exc_tb)

    def update_batch(self, items_in_batch: int) -> None:
        """Update progress after processing a batch.

        Args:
            items_in_batch: Number of items processed in this batch
        """
        self.processed_batches += 1
        self.processed_items += items_in_batch

        self.tracker.update_task(self.batch_task, advance=1)
        self.tracker.update_task(self.item_task, advance=items_in_batch)

    def get_progress_info(self) -> Dict[str, Any]:
        """Get current progress information.

        Returns:
            Dictionary with progress information
        """
        return {
            "processed_batches": self.processed_batches,
            "total_batches": self.total_batches,
            "processed_items": self.processed_items,
            "total_items": self.total_items,
            "batch_progress": self.processed_batches / self.total_batches * 100,
            "item_progress": self.processed_items / self.total_items * 100,
        }


class SimpleProgressCallback:
    """Simple callback for git progress reporting."""

    def __init__(self, operation_name: str = "Git operation"):
        """Initialize callback.

        Args:
            operation_name: Name of the git operation
        """
        self.operation_name = operation_name
        self.last_update = 0

    def __call__(
        self, op_code: int, cur_count: int, max_count: int = None, message: str = ""
    ):
        """Progress callback for git operations.

        Args:
            op_code: Operation code
            cur_count: Current count
            max_count: Maximum count
            message: Progress message
        """
        if max_count:
            percentage = (cur_count / max_count) * 100
            # Only log every 10% to avoid spam
            if percentage - self.last_update >= 10:
                logger.info(
                    f"{self.operation_name}: {percentage:.0f}% ({cur_count}/{max_count})"
                )
                self.last_update = percentage
        else:
            logger.debug(f"{self.operation_name}: {message}")


def create_git_progress_callback(operation_name: str) -> SimpleProgressCallback:
    """Create a progress callback for git operations.

    Args:
        operation_name: Name of the git operation

    Returns:
        Progress callback function
    """
    return SimpleProgressCallback(operation_name)

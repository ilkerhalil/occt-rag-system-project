"""OCCT repository management module."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

import git
from git.exc import GitCommandError, InvalidGitRepositoryError
from occt_rag.src.core.exceptions import RepositoryError
from occt_rag.src.data.models import RepositoryInfo

logger = logging.getLogger(__name__)


class OCCTRepository:
    """Manages OCCT repository operations including cloning, updating, and validation."""

    REPO_URL = "https://github.com/Open-Cascade-SAS/OCCT.git"

    def __init__(self, repo_path: Path):
        """Initialize repository manager.

        Args:
            repo_path: Local path where repository should be stored
        """
        self.repo_path = Path(repo_path)
        self.repo: Optional[git.Repo] = None

    def clone_or_update(
        self, progress_callback: Optional[callable] = None, depth: Optional[int] = None
    ) -> bool:
        """Clone repository or update if it already exists.

        Args:
            progress_callback: Optional callback for progress updates
            depth: Optional shallow clone depth

        Returns:
            True if successful, False otherwise

        Raises:
            RepositoryError: If operation fails
        """
        try:
            if self.repo_path.exists() and self._is_valid_occt_repo():
                logger.info(f"Repository exists at {self.repo_path}, updating...")
                return self._update_repository(progress_callback)
            else:
                logger.info(f"Cloning OCCT repository to {self.repo_path}")
                return self._clone_repository(progress_callback, depth)

        except GitCommandError as e:
            error_msg = f"Git operation failed: {e}"
            logger.error(error_msg)
            raise RepositoryError(error_msg, str(e))
        except Exception as e:
            error_msg = f"Repository operation failed: {e}"
            logger.error(error_msg)
            raise RepositoryError(error_msg, str(e))

    def _clone_repository(
        self, progress_callback: Optional[callable] = None, depth: Optional[int] = None
    ) -> bool:
        """Clone the OCCT repository.

        Args:
            progress_callback: Optional callback for progress updates
            depth: Optional shallow clone depth

        Returns:
            True if successful
        """
        # Create parent directory if it doesn't exist
        self.repo_path.parent.mkdir(parents=True, exist_ok=True)

        # Remove existing directory if it exists but is invalid
        if self.repo_path.exists():
            import shutil

            shutil.rmtree(self.repo_path)

        clone_kwargs = {
            "progress": progress_callback,
            "recursive": True,  # Include submodules
        }

        if depth:
            clone_kwargs["depth"] = depth

        self.repo = git.Repo.clone_from(self.REPO_URL, self.repo_path, **clone_kwargs)

        logger.info(f"Successfully cloned OCCT repository to {self.repo_path}")
        return True

    def _update_repository(self, progress_callback: Optional[callable] = None) -> bool:
        """Update existing repository.

        Args:
            progress_callback: Optional callback for progress updates

        Returns:
            True if successful
        """
        self.repo = git.Repo(self.repo_path)

        # Fetch latest changes
        origin = self.repo.remotes.origin
        origin.fetch(progress=progress_callback)

        # Get current branch
        current_branch = self.repo.active_branch

        # Pull latest changes
        origin.pull(current_branch.name, progress=progress_callback)

        logger.info(f"Successfully updated OCCT repository at {self.repo_path}")
        return True

    def get_repo_info(self) -> RepositoryInfo:
        """Get repository metadata and information.

        Returns:
            Repository information object

        Raises:
            RepositoryError: If repository is not valid
        """
        if not self._is_valid_occt_repo():
            raise RepositoryError("Invalid or missing OCCT repository")

        try:
            if not self.repo:
                self.repo = git.Repo(self.repo_path)

            # Get current commit and branch info
            current_commit = self.repo.head.commit.hexsha
            current_branch = (
                self.repo.active_branch.name if self.repo.active_branch else None
            )

            # Get last commit date as last updated time
            last_commit_date = datetime.fromtimestamp(
                self.repo.head.commit.committed_date
            )

            return RepositoryInfo(
                url=self.REPO_URL,
                local_path=self.repo_path,
                current_commit=current_commit,
                current_branch=current_branch,
                last_updated=last_commit_date,
                is_valid=True,
            )

        except Exception as e:
            error_msg = f"Failed to get repository info: {e}"
            logger.error(error_msg)
            raise RepositoryError(error_msg, str(e))

    def is_repo_valid(self) -> bool:
        """Check if repository is valid OCCT repository.

        Returns:
            True if repository is valid OCCT repo
        """
        return self._is_valid_occt_repo()

    def _is_valid_occt_repo(self) -> bool:
        """Internal method to validate OCCT repository.

        Returns:
            True if valid OCCT repository
        """
        try:
            if not self.repo_path.exists():
                return False

            # Try to open as git repository
            repo = git.Repo(self.repo_path)

            # Check if it's the OCCT repository by looking for characteristic files/dirs
            occt_markers = [
                "src/OpenGl",
                "src/gp",
                "src/TopoDS",
                "src/BRepAlgoAPI",
                "inc",
                "CMakeLists.txt",
            ]

            for marker in occt_markers:
                if not (self.repo_path / marker).exists():
                    logger.warning(f"OCCT marker not found: {marker}")
                    return False

            # Check remote URL contains OCCT
            try:
                origin_url = repo.remotes.origin.url
                if "OCCT" not in origin_url:
                    logger.warning(
                        f"Repository URL doesn't appear to be OCCT: {origin_url}"
                    )
                    return False
            except Exception:
                logger.warning("Could not verify remote URL")

            self.repo = repo
            return True

        except InvalidGitRepositoryError:
            logger.warning(f"Invalid git repository at {self.repo_path}")
            return False
        except Exception as e:
            logger.warning(f"Error validating repository: {e}")
            return False

    def get_file_count(self) -> Dict[str, int]:
        """Get count of different file types in repository.

        Returns:
            Dictionary with file type counts
        """
        if not self.is_repo_valid():
            return {}

        counts = {
            "total": 0,
            "headers": 0,
            "sources": 0,
            "docs": 0,
            "examples": 0,
            "tests": 0,
        }

        try:
            for file_path in self.repo_path.rglob("*"):
                if file_path.is_file():
                    counts["total"] += 1

                    path_str = str(file_path).lower()
                    suffix = file_path.suffix.lower()

                    # Categorize by priority - each file goes to one category only
                    if "test" in path_str:
                        counts["tests"] += 1
                    elif "sample" in path_str or "example" in path_str:
                        counts["examples"] += 1
                    elif suffix in [".md", ".rst", ".txt", ".dox"]:
                        counts["docs"] += 1
                    elif suffix in [".h", ".hxx", ".hpp"]:
                        counts["headers"] += 1
                    elif suffix in [".cpp", ".cxx", ".c"]:
                        counts["sources"] += 1

        except Exception as e:
            logger.error(f"Error counting files: {e}")

        return counts

    def get_repository_size(self) -> int:
        """Get total size of repository in bytes.

        Returns:
            Repository size in bytes
        """
        if not self.repo_path.exists():
            return 0

        total_size = 0
        try:
            for file_path in self.repo_path.rglob("*"):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except Exception as e:
            logger.error(f"Error calculating repository size: {e}")

        return total_size

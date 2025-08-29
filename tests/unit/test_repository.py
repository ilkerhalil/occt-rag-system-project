"""Tests for OCCT repository management."""

from unittest.mock import Mock, patch

import pytest
from occt_rag.src.core.exceptions import RepositoryError
from occt_rag.src.data.repository import OCCTRepository


class TestOCCTRepository:
    """Test cases for OCCT repository management."""

    def test_init(self, temp_dir):
        """Test repository initialization."""
        repo_path = temp_dir / "OCCT"
        repo = OCCTRepository(repo_path)

        assert repo.repo_path == repo_path
        assert repo.repo is None
        assert repo.REPO_URL == "https://github.com/Open-Cascade-SAS/OCCT.git"

    def test_is_repo_valid_nonexistent(self, temp_dir):
        """Test validation of non-existent repository."""
        repo_path = temp_dir / "nonexistent"
        repo = OCCTRepository(repo_path)

        assert not repo.is_repo_valid()

    def test_is_repo_valid_empty_dir(self, temp_dir):
        """Test validation of empty directory."""
        repo_path = temp_dir / "empty"
        repo_path.mkdir()
        repo = OCCTRepository(repo_path)

        assert not repo.is_repo_valid()

    @patch("git.Repo")
    def test_is_repo_valid_fake_occt(self, mock_git_repo, temp_dir):
        """Test validation of fake OCCT repository."""
        repo_path = temp_dir / "fake_occt"
        repo_path.mkdir()

        # Create some OCCT marker directories
        (repo_path / "src" / "OpenGl").mkdir(parents=True)
        (repo_path / "src" / "gp").mkdir(parents=True)
        (repo_path / "src" / "TopoDS").mkdir(parents=True)
        (repo_path / "src" / "BRepAlgoAPI").mkdir(parents=True)
        (repo_path / "inc").mkdir()
        (repo_path / "CMakeLists.txt").touch()

        # Mock git repo
        mock_repo_instance = Mock()
        mock_remote = Mock()
        mock_remote.url = "https://github.com/Open-Cascade-SAS/OCCT.git"
        mock_repo_instance.remotes.origin = mock_remote
        mock_git_repo.return_value = mock_repo_instance

        repo = OCCTRepository(repo_path)

        assert repo.is_repo_valid()
        assert repo.repo == mock_repo_instance

    @patch("git.Repo.clone_from")
    def test_clone_repository_success(self, mock_clone, temp_dir):
        """Test successful repository cloning."""
        repo_path = temp_dir / "OCCT"
        repo = OCCTRepository(repo_path)

        # Mock successful clone
        mock_repo = Mock()
        mock_clone.return_value = mock_repo

        result = repo._clone_repository()

        assert result is True
        assert repo.repo == mock_repo
        mock_clone.assert_called_once()

    @patch("git.Repo")
    def test_update_repository_success(self, mock_git_repo, temp_dir):
        """Test successful repository update."""
        repo_path = temp_dir / "OCCT"
        repo_path.mkdir()
        repo = OCCTRepository(repo_path)

        # Mock git repo and operations
        mock_repo = Mock()
        mock_branch = Mock()
        mock_branch.name = "master"
        mock_repo.active_branch = mock_branch

        mock_origin = Mock()
        mock_repo.remotes.origin = mock_origin

        mock_git_repo.return_value = mock_repo

        result = repo._update_repository()

        assert result is True
        mock_origin.fetch.assert_called_once()
        mock_origin.pull.assert_called_once_with("master", progress=None)

    def test_get_file_count_invalid_repo(self, temp_dir):
        """Test file count for invalid repository."""
        repo_path = temp_dir / "invalid"
        repo = OCCTRepository(repo_path)

        counts = repo.get_file_count()
        assert counts == {}

    def test_get_file_count_valid_repo(self, temp_dir):
        """Test file count for valid repository."""
        repo_path = temp_dir / "myrepo"  # Neutral name
        repo_path.mkdir()

        # Create test files with better names
        (repo_path / "geometry.h").touch()  # header
        (repo_path / "engine.cpp").touch()  # source
        (repo_path / "README.md").touch()  # docs

        # Create examples directory and file
        examples_dir = repo_path / "examples"
        examples_dir.mkdir(exist_ok=True)
        (examples_dir / "demo.cpp").touch()  # example

        # Create tests directory and file
        tests_dir = repo_path / "tests"
        tests_dir.mkdir(exist_ok=True)
        (tests_dir / "unit_test.cpp").touch()  # test

        repo = OCCTRepository(repo_path)

        # Mock is_repo_valid to return True
        repo.is_repo_valid = Mock(return_value=True)

        counts = repo.get_file_count()

        assert counts["total"] == 5
        assert counts["headers"] == 1
        assert counts["sources"] == 1
        assert counts["docs"] == 1
        assert counts["examples"] == 1
        assert counts["tests"] == 1

    def test_get_repository_size_nonexistent(self, temp_dir):
        """Test repository size for non-existent repository."""
        repo_path = temp_dir / "nonexistent"
        repo = OCCTRepository(repo_path)

        size = repo.get_repository_size()
        assert size == 0

    def test_get_repository_size_with_files(self, temp_dir):
        """Test repository size calculation."""
        repo_path = temp_dir / "test_repo"
        repo_path.mkdir()

        # Create test files with known content
        test_file = repo_path / "test.txt"
        test_file.write_text("Hello, World!")

        repo = OCCTRepository(repo_path)
        size = repo.get_repository_size()

        assert size >= len("Hello, World!")

    @patch("git.Repo")
    def test_get_repo_info_success(self, mock_git_repo, temp_dir):
        """Test getting repository information."""
        repo_path = temp_dir / "OCCT"
        repo_path.mkdir()

        # Create OCCT markers
        (repo_path / "src" / "OpenGl").mkdir(parents=True)
        (repo_path / "src" / "gp").mkdir(parents=True)
        (repo_path / "src" / "TopoDS").mkdir(parents=True)
        (repo_path / "src" / "BRepAlgoAPI").mkdir(parents=True)
        (repo_path / "inc").mkdir(parents=True)
        (repo_path / "CMakeLists.txt").touch()

        repo = OCCTRepository(repo_path)

        # Mock git repo
        mock_repo_instance = Mock()
        mock_commit = Mock()
        mock_commit.hexsha = "abc123"
        mock_commit.committed_date = 1234567890
        mock_repo_instance.head.commit = mock_commit

        mock_branch = Mock()
        mock_branch.name = "master"
        mock_repo_instance.active_branch = mock_branch

        mock_remote = Mock()
        mock_remote.url = "https://github.com/Open-Cascade-SAS/OCCT.git"
        mock_repo_instance.remotes.origin = mock_remote

        mock_git_repo.return_value = mock_repo_instance

        repo_info = repo.get_repo_info()

        assert repo_info.url == OCCTRepository.REPO_URL
        assert repo_info.local_path == repo_path
        assert repo_info.current_commit == "abc123"
        assert repo_info.current_branch == "master"
        assert repo_info.is_valid is True

    def test_get_repo_info_invalid_repo(self, temp_dir):
        """Test getting repository info for invalid repository."""
        repo_path = temp_dir / "invalid"
        repo = OCCTRepository(repo_path)

        with pytest.raises(RepositoryError):
            repo.get_repo_info()

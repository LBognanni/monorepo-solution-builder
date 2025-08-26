import pytest
import os
from pathlib import Path
from unittest.mock import patch, mock_open
from create_solution.path_utils import (
    resolve_project_reference,
    validate_project_exists,
    get_project_filename,
    get_solution_folder
)


class TestResolveProjectReference:
    def test_resolve_relative_reference_parent_directory(self):
        base_path = "/path/to/ProjectA/ProjectA.csproj"
        relative_ref = "../ProjectB/ProjectB.csproj"
        expected_path = Path("/path/to/ProjectB/ProjectB.csproj")
        
        result = resolve_project_reference(base_path, relative_ref)
        assert Path(result) == expected_path.resolve()

    def test_resolve_current_directory_reference(self):
        base_path = "/path/to/ProjectA/ProjectA.csproj"
        relative_ref = "./ProjectB.csproj"
        expected_path = Path("/path/to/ProjectA/ProjectB.csproj")
        
        result = resolve_project_reference(base_path, relative_ref)
        assert Path(result) == expected_path.resolve()

    def test_resolve_deep_relative_reference(self):
        base_path = "/path/to/deep/ProjectA/ProjectA.csproj"
        relative_ref = "../../other/ProjectB/ProjectB.csproj"
        expected_path = Path("/path/to/other/ProjectB/ProjectB.csproj")
        
        result = resolve_project_reference(base_path, relative_ref)
        assert Path(result) == expected_path.resolve()

    @patch('os.name', 'nt')
    def test_resolve_windows_paths(self):
        base_path = r"C:\path\to\ProjectA\ProjectA.csproj"
        relative_ref = r"..\ProjectB\ProjectB.csproj"
        expected = r"C:\path\to\ProjectB\ProjectB.csproj"
        
        result = resolve_project_reference(base_path, relative_ref)
        assert result == expected


class TestValidateProjectExists:
    @patch('os.path.exists')
    @patch('os.path.isfile')
    def test_validate_existing_file(self, mock_isfile, mock_exists):
        mock_exists.return_value = True
        mock_isfile.return_value = True
        
        result = validate_project_exists("/path/to/project.csproj")
        assert result is True
        mock_exists.assert_called_once_with("/path/to/project.csproj")
        mock_isfile.assert_called_once_with("/path/to/project.csproj")

    @patch('os.path.exists')
    def test_validate_nonexistent_file(self, mock_exists):
        mock_exists.return_value = False
        
        result = validate_project_exists("/path/to/missing.csproj")
        assert result is False
        mock_exists.assert_called_once_with("/path/to/missing.csproj")

    @patch('os.path.exists')
    @patch('os.path.isfile')
    def test_validate_directory_not_file(self, mock_isfile, mock_exists):
        mock_exists.return_value = True
        mock_isfile.return_value = False
        
        result = validate_project_exists("/path/to/directory")
        assert result is False


class TestGetProjectFilename:
    def test_get_filename_from_unix_path(self):
        path = "/path/to/ProjectA/ProjectA.csproj"
        expected = "ProjectA.csproj"
        
        result = get_project_filename(path)
        assert result == expected

    def test_get_filename_from_windows_path(self):
        path = r"C:\path\to\ProjectA\ProjectA.csproj"
        expected = "ProjectA.csproj"
        
        result = get_project_filename(path)
        assert result == expected

    def test_get_filename_no_directory(self):
        path = "ProjectA.csproj"
        expected = "ProjectA.csproj"
        
        result = get_project_filename(path)
        assert result == expected


class TestGetSolutionFolder:
    def test_project_directly_under_src(self):
        path = "/path/to/src/ProjectA/ProjectA.csproj"
        
        result = get_solution_folder(path)
        assert result is None

    def test_project_under_single_folder(self):
        path = "/path/to/src/Web/ProjectB/ProjectB.csproj"
        
        result = get_solution_folder(path)
        assert result == "Web"

    def test_project_under_nested_folders(self):
        path = "/path/to/src/Assets/test/ProjectC/ProjectC.csproj"
        
        result = get_solution_folder(path)
        assert result == "Assets"

    def test_project_under_deep_nested_folders(self):
        path = "/path/to/src/Web/Features/Api/ProjectD/ProjectD.csproj"
        
        result = get_solution_folder(path)
        assert result == "Web"

    def test_windows_path_with_folder(self):
        path = r"C:\Dev\Rapptr\src\Web\ProjectE\ProjectE.csproj"
        
        result = get_solution_folder(path)
        assert result == "Web"

    def test_no_src_directory(self):
        path = "/path/to/ProjectF/ProjectF.csproj"
        
        result = get_solution_folder(path)
        assert result is None

    def test_src_at_end_of_path(self):
        path = "/path/to/src/ProjectG.csproj"
        
        result = get_solution_folder(path)
        assert result is None

    def test_multiple_src_directories(self):
        path = "/path/src/other/src/Web/ProjectH/ProjectH.csproj"
        
        result = get_solution_folder(path)
        assert result == "Web"

    def test_case_insensitive_src(self):
        path = "/path/to/SRC/Web/ProjectI/ProjectI.csproj"
        
        result = get_solution_folder(path)
        assert result == "Web"
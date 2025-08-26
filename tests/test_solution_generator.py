import pytest
from unittest.mock import patch, MagicMock
import subprocess
from create_solution.solution_generator import create_solution
from create_solution.exceptions import DotnetCliError


class TestCreateSolution:
    @patch('subprocess.run')
    def test_create_solution_success(self, mock_run):
        # Mock successful subprocess calls
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        projects = {
            "/path/to/ProjectA/ProjectA.csproj",
            "/path/to/ProjectB/ProjectB.csproj",
            "/path/to/ProjectC/ProjectC.csproj"
        }
        
        create_solution("MySolution.sln", projects)
        
        # Verify the correct sequence of calls
        expected_calls = [
            # First call: create solution
            ((['dotnet', 'new', 'sln', '-n', 'MySolution', '--force'],), 
             {'check': True, 'capture_output': True, 'text': True}),
            # Subsequent calls: add projects
            ((['dotnet', 'sln', 'MySolution.sln', 'add', '/path/to/ProjectA/ProjectA.csproj'],),
             {'check': True, 'capture_output': True, 'text': True}),
            ((['dotnet', 'sln', 'MySolution.sln', 'add', '/path/to/ProjectB/ProjectB.csproj'],),
             {'check': True, 'capture_output': True, 'text': True}),
            ((['dotnet', 'sln', 'MySolution.sln', 'add', '/path/to/ProjectC/ProjectC.csproj'],),
             {'check': True, 'capture_output': True, 'text': True})
        ]
        
        assert mock_run.call_count == 4
        
        # Check that new solution was called first
        first_call = mock_run.call_args_list[0]
        assert first_call[0][0] == ['dotnet', 'new', 'sln', '-n', 'MySolution', '--force']
        
        # Check that all projects were added
        add_calls = mock_run.call_args_list[1:]
        added_projects = set()
        for call in add_calls:
            command = call[0][0]
            assert command[:4] == ['dotnet', 'sln', 'MySolution.sln', 'add']
            added_projects.add(command[4])
        
        assert added_projects == projects

    @patch('subprocess.run')
    def test_create_solution_new_fails(self, mock_run):
        # Mock failure when creating new solution
        mock_run.side_effect = subprocess.CalledProcessError(
            1, ['dotnet', 'new', 'sln', '-n', 'MySolution', '--force'], 
            stderr="Solution creation failed"
        )
        
        projects = {"/path/to/ProjectA/ProjectA.csproj"}
        
        with pytest.raises(DotnetCliError) as exc_info:
            create_solution("MySolution.sln", projects)
        
        assert "Failed to create solution" in str(exc_info.value)
        assert "Solution creation failed" in str(exc_info.value)
        
        # Should only call new, not add
        assert mock_run.call_count == 1

    @patch('subprocess.run')
    def test_create_solution_add_fails(self, mock_run):
        # Mock success for new, failure for add
        def side_effect(*args, **kwargs):
            command = args[0]
            if 'new' in command:
                return MagicMock(returncode=0, stdout="", stderr="")
            elif 'add' in command:
                raise subprocess.CalledProcessError(
                    1, command, stderr="Failed to add project"
                )
        
        mock_run.side_effect = side_effect
        
        projects = {"/path/to/ProjectA/ProjectA.csproj"}
        
        with pytest.raises(DotnetCliError) as exc_info:
            create_solution("MySolution.sln", projects)
        
        assert "Failed to add project" in str(exc_info.value)
        assert "/path/to/ProjectA/ProjectA.csproj" in str(exc_info.value)
        
        # Should call new and then add (which fails)
        assert mock_run.call_count == 2

    @patch('subprocess.run')
    def test_create_solution_empty_projects(self, mock_run):
        # Test with empty project set
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        projects = set()
        
        create_solution("MySolution.sln", projects)
        
        # Should only create solution, no add calls
        assert mock_run.call_count == 1
        assert mock_run.call_args[0][0] == ['dotnet', 'new', 'sln', '-n', 'MySolution', '--force']

    @patch('subprocess.run')
    def test_create_solution_single_project(self, mock_run):
        # Test with single project
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        projects = {"/path/to/ProjectA/ProjectA.csproj"}
        
        create_solution("MySolution.sln", projects)
        
        # Should call new and one add
        assert mock_run.call_count == 2
        
        calls = mock_run.call_args_list
        assert calls[0][0][0] == ['dotnet', 'new', 'sln', '-n', 'MySolution', '--force']
        assert calls[1][0][0] == ['dotnet', 'sln', 'MySolution.sln', 'add', '/path/to/ProjectA/ProjectA.csproj']

    @patch('subprocess.run')  
    def test_solution_commands_sequence(self, mock_run):
        # Verify exact sequence: dotnet sln new, then multiple dotnet sln add
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        projects = {
            "/path/ProjectA/ProjectA.csproj",
            "/path/ProjectB/ProjectB.csproj"
        }
        
        create_solution("TestSolution.sln", projects)
        
        # Verify call sequence
        calls = mock_run.call_args_list
        
        # First call should be 'new'
        assert calls[0][0][0] == ['dotnet', 'new', 'sln', '-n', 'TestSolution', '--force']
        
        # Remaining calls should be 'add'
        for i in range(1, len(calls)):
            command = calls[i][0][0]
            assert command[0:4] == ['dotnet', 'sln', 'TestSolution.sln', 'add']
            assert command[4] in projects
        
        # Check all subprocess calls use correct parameters
        for call in calls:
            assert call[1]['check'] is True
            assert call[1]['capture_output'] is True
            assert call[1]['text'] is True

    @patch('subprocess.run')
    def test_create_solution_with_spaces_in_path(self, mock_run):
        # Test paths with spaces are handled correctly
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        projects = {"/path with spaces/Project A/ProjectA.csproj"}
        
        create_solution("MySolution.sln", projects)
        
        # Verify the path with spaces is passed correctly
        add_call = mock_run.call_args_list[1]
        expected_command = ['dotnet', 'sln', 'MySolution.sln', 'add', '/path with spaces/Project A/ProjectA.csproj']
        assert add_call[0][0] == expected_command

    @patch('create_solution.solution_generator.get_solution_folder')
    @patch('subprocess.run')
    def test_create_solution_with_folders(self, mock_run, mock_get_folder):
        # Test projects are organized into solution folders
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        # Mock folder detection
        def folder_side_effect(path):
            if 'Web' in path:
                return 'Web'
            elif 'Assets' in path:
                return 'Assets'
            else:
                return None
        
        mock_get_folder.side_effect = folder_side_effect
        
        projects = {
            "/path/src/ProjectA/ProjectA.csproj",           # No folder
            "/path/src/Web/ProjectB/ProjectB.csproj",       # Web folder
            "/path/src/Web/ProjectC/ProjectC.csproj",       # Web folder  
            "/path/src/Assets/ProjectD/ProjectD.csproj"     # Assets folder
        }
        
        create_solution("TestSolution.sln", projects)
        
        # Verify dotnet commands called
        calls = mock_run.call_args_list
        
        # First call should create solution
        assert calls[0][0][0] == ['dotnet', 'new', 'sln', '-n', 'TestSolution', '--force']
        
        # Should have calls for projects without folders and projects with folders
        add_calls = calls[1:]  # Skip solution creation call
        
        # Count calls by type
        regular_adds = []
        folder_adds = []
        
        for call in add_calls:
            command = call[0][0]
            if '--solution-folder' in command:
                folder_adds.append(command)
            else:
                regular_adds.append(command)
        
        # Should have 1 regular add (ProjectA) and 3 folder adds (ProjectB, ProjectC, ProjectD)
        assert len(regular_adds) == 1
        assert len(folder_adds) == 3
        
        # Verify regular add doesn't have solution folder
        assert regular_adds[0] == ['dotnet', 'sln', 'TestSolution.sln', 'add', '/path/src/ProjectA/ProjectA.csproj']
        
        # Verify folder adds have correct format
        web_adds = [cmd for cmd in folder_adds if '--solution-folder' in cmd and 'Web' in cmd]
        assets_adds = [cmd for cmd in folder_adds if '--solution-folder' in cmd and 'Assets' in cmd]
        
        assert len(web_adds) == 2  # ProjectB and ProjectC
        assert len(assets_adds) == 1  # ProjectD
        
        # Check specific folder command format
        for cmd in web_adds:
            assert cmd[-2:] == ['--solution-folder', 'Web']
        
        for cmd in assets_adds:
            assert cmd[-2:] == ['--solution-folder', 'Assets']

    @patch('create_solution.solution_generator.get_solution_folder')
    @patch('subprocess.run')
    def test_create_solution_folder_add_fails(self, mock_run, mock_get_folder):
        # Test failure when adding project to solution folder
        mock_get_folder.return_value = 'Web'
        
        def run_side_effect(*args, **kwargs):
            command = args[0]
            if '--solution-folder' in command:
                raise subprocess.CalledProcessError(
                    1, command, stderr="Failed to add to folder"
                )
            return MagicMock(returncode=0, stdout="", stderr="")
        
        mock_run.side_effect = run_side_effect
        
        projects = {"/path/src/Web/ProjectB/ProjectB.csproj"}
        
        with pytest.raises(DotnetCliError) as exc_info:
            create_solution("TestSolution.sln", projects)
        
        assert "Failed to add project" in str(exc_info.value)
        assert "solution folder Web" in str(exc_info.value)
        assert "Failed to add to folder" in str(exc_info.value)

    @patch('create_solution.solution_generator.get_solution_folder')
    @patch('subprocess.run')
    def test_create_solution_mixed_projects_and_folders(self, mock_run, mock_get_folder):
        # Test mix of projects with and without folders
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        
        def folder_side_effect(path):
            if 'Web' in path:
                return 'Web'
            return None
        
        mock_get_folder.side_effect = folder_side_effect
        
        projects = {
            "/path/src/ProjectA/ProjectA.csproj",           # No folder
            "/path/src/ProjectB/ProjectB.csproj",           # No folder
            "/path/src/Web/ProjectC/ProjectC.csproj"        # Web folder
        }
        
        create_solution("MixedSolution.sln", projects)
        
        calls = mock_run.call_args_list
        add_calls = calls[1:]  # Skip solution creation
        
        # Should have 2 regular adds and 1 folder add
        regular_adds = [call for call in add_calls if '--solution-folder' not in call[0][0]]
        folder_adds = [call for call in add_calls if '--solution-folder' in call[0][0]]
        
        assert len(regular_adds) == 2
        assert len(folder_adds) == 1
        
        # Verify folder add has correct format
        folder_cmd = folder_adds[0][0][0]
        assert folder_cmd[-2:] == ['--solution-folder', 'Web']
        assert '/path/src/Web/ProjectC/ProjectC.csproj' in folder_cmd
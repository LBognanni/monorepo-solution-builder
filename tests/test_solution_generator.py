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
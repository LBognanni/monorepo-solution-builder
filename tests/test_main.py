import pytest
import sys
import os
from unittest.mock import patch, MagicMock
from create_solution.main import main, parse_arguments, validate_arguments, handle_single_mode, handle_config_mode
from create_solution.exceptions import ProjectNotFoundError, DotnetCliError, InvalidProjectFileError


class TestParseArguments:
    def test_parse_arguments_short_option(self):
        args = ['-o', 'MySolution.sln', 'project1.csproj', 'project2.csproj']
        
        with patch.object(sys, 'argv', ['main.py'] + args):
            parsed = parse_arguments()
        
        assert parsed.output == 'MySolution.sln'
        assert parsed.config is None
        assert parsed.projects == ['project1.csproj', 'project2.csproj']

    def test_parse_arguments_long_option(self):
        args = ['--output', 'MySolution.sln', 'project1.csproj', 'project2.csproj']
        
        with patch.object(sys, 'argv', ['main.py'] + args):
            parsed = parse_arguments()
        
        assert parsed.output == 'MySolution.sln'
        assert parsed.config is None
        assert parsed.projects == ['project1.csproj', 'project2.csproj']

    def test_parse_arguments_config_short_option(self):
        args = ['-c', 'config.json']
        
        with patch.object(sys, 'argv', ['main.py'] + args):
            parsed = parse_arguments()
        
        assert parsed.config == 'config.json'
        assert parsed.output is None
        assert parsed.projects == []

    def test_parse_arguments_config_long_option(self):
        args = ['--config', 'my-config.json']
        
        with patch.object(sys, 'argv', ['main.py'] + args):
            parsed = parse_arguments()
        
        assert parsed.config == 'my-config.json'
        assert parsed.output is None
        assert parsed.projects == []

    def test_parse_arguments_single_project(self):
        args = ['-o', 'MySolution.sln', 'project.csproj']
        
        with patch.object(sys, 'argv', ['main.py'] + args):
            parsed = parse_arguments()
        
        assert parsed.output == 'MySolution.sln'
        assert parsed.projects == ['project.csproj']

    def test_parse_arguments_multiple_projects(self):
        args = ['-o', 'MySolution.sln', 'proj1.csproj', 'proj2.csproj', 'proj3.csproj']
        
        with patch.object(sys, 'argv', ['main.py'] + args):
            parsed = parse_arguments()
        
        assert parsed.output == 'MySolution.sln'
        assert parsed.projects == ['proj1.csproj', 'proj2.csproj', 'proj3.csproj']


class TestValidateArguments:
    @patch('os.path.exists')
    def test_validate_arguments_success(self, mock_exists):
        mock_exists.return_value = True
        
        args = MagicMock()
        args.output = 'MySolution.sln'
        args.config = None
        args.projects = ['project1.csproj', 'project2.csproj']
        
        # Should not raise exception
        validate_arguments(args)

    def test_validate_arguments_missing_sln_extension(self):
        args = MagicMock()
        args.output = 'MySolution.txt'  # Wrong extension
        args.config = None
        args.projects = ['project1.csproj']
        
        with pytest.raises(ValueError) as exc_info:
            validate_arguments(args)
        
        assert ".sln extension" in str(exc_info.value)

    @patch('os.path.exists')
    def test_validate_arguments_missing_project_file(self, mock_exists):
        def exists_side_effect(path):
            return path != 'missing.csproj'
        
        mock_exists.side_effect = exists_side_effect
        
        args = MagicMock()
        args.output = 'MySolution.sln'
        args.config = None
        args.projects = ['existing.csproj', 'missing.csproj']
        
        with pytest.raises(FileNotFoundError) as exc_info:
            validate_arguments(args)
        
        assert "missing.csproj" in str(exc_info.value)

    def test_validate_arguments_non_csproj_file(self):
        args = MagicMock()
        args.output = 'MySolution.sln'
        args.config = None
        args.projects = ['project.txt']  # Wrong extension
        
        with pytest.raises(ValueError) as exc_info:
            validate_arguments(args)
        
        assert ".csproj extension" in str(exc_info.value)

    @patch('os.path.exists')
    def test_validate_arguments_config_mode_success(self, mock_exists):
        mock_exists.return_value = True
        
        args = MagicMock()
        args.config = 'config.json'
        args.output = None
        args.projects = []
        
        # Should not raise exception
        validate_arguments(args)

    @patch('os.path.exists')
    def test_validate_arguments_config_file_not_found(self, mock_exists):
        mock_exists.return_value = False
        
        args = MagicMock()
        args.config = 'missing.json'
        args.output = None
        args.projects = []
        
        with pytest.raises(FileNotFoundError) as exc_info:
            validate_arguments(args)
        
        assert "Configuration file not found" in str(exc_info.value)

    @patch('os.path.exists') 
    def test_validate_arguments_config_with_projects(self, mock_exists):
        mock_exists.return_value = True
        
        args = MagicMock()
        args.config = 'config.json'
        args.output = None
        args.projects = ['project.csproj']  # Should not have projects in config mode
        
        with pytest.raises(ValueError) as exc_info:
            validate_arguments(args)
        
        assert "Cannot specify project files when using configuration file mode" in str(exc_info.value)

    def test_validate_arguments_output_without_projects(self):
        args = MagicMock()
        args.config = None
        args.output = 'MySolution.sln'
        args.projects = []  # Missing projects
        
        with pytest.raises(ValueError) as exc_info:
            validate_arguments(args)
        
        assert "Must provide at least one project file when using -o/--output" in str(exc_info.value)

    def test_validate_arguments_neither_config_nor_output(self):
        args = MagicMock()
        args.config = None
        args.output = None
        args.projects = []
        
        with pytest.raises(ValueError) as exc_info:
            validate_arguments(args)
        
        assert "Must specify either -c/--config or -o/--output" in str(exc_info.value)


class TestMain:
    @patch('create_solution.main.create_solution')
    @patch('create_solution.main.resolve_all_dependencies')
    @patch('create_solution.main.validate_arguments')
    @patch('create_solution.main.parse_arguments')
    def test_main_success(self, mock_parse, mock_validate, mock_resolve, mock_create):
        # Setup mocks
        mock_args = MagicMock()
        mock_args.config = None  # Single mode
        mock_args.output = 'MySolution.sln'
        mock_args.projects = ['project1.csproj', 'project2.csproj']
        mock_parse.return_value = mock_args
        
        mock_resolve.return_value = {
            '/abs/path/project1.csproj',
            '/abs/path/project2.csproj',
            '/abs/path/project3.csproj'  # Additional dependency
        }
        
        # Call main
        result = main()
        
        # Verify flow
        mock_parse.assert_called_once()
        mock_validate.assert_called_once_with(mock_args)
        mock_resolve.assert_called_once_with(['project1.csproj', 'project2.csproj'])
        mock_create.assert_called_once_with('MySolution.sln', mock_resolve.return_value)
        
        assert result == 0

    @patch('create_solution.main.validate_arguments')
    @patch('create_solution.main.parse_arguments')
    def test_main_validation_error(self, mock_parse, mock_validate):
        mock_args = MagicMock()
        mock_args.config = None  # Single mode
        mock_parse.return_value = mock_args
        mock_validate.side_effect = ValueError("Invalid arguments")
        
        with patch('builtins.print') as mock_print:
            result = main()
        
        mock_print.assert_called_with("Error: Invalid arguments")
        assert result == 1

    @patch('create_solution.main.resolve_all_dependencies')
    @patch('create_solution.main.validate_arguments')
    @patch('create_solution.main.parse_arguments')
    def test_main_project_not_found_error(self, mock_parse, mock_validate, mock_resolve):
        mock_args = MagicMock()
        mock_args.config = None  # Single mode
        mock_parse.return_value = mock_args
        mock_resolve.side_effect = ProjectNotFoundError("Project not found: missing.csproj")
        
        with patch('builtins.print') as mock_print:
            result = main()
        
        mock_print.assert_called_with("Error: Project not found: missing.csproj")
        assert result == 2

    @patch('create_solution.main.create_solution')
    @patch('create_solution.main.resolve_all_dependencies')
    @patch('create_solution.main.validate_arguments')
    @patch('create_solution.main.parse_arguments')
    def test_main_dotnet_cli_error(self, mock_parse, mock_validate, mock_resolve, mock_create):
        mock_args = MagicMock()
        mock_args.config = None  # Single mode
        mock_parse.return_value = mock_args
        mock_resolve.return_value = {'/path/project.csproj'}
        mock_create.side_effect = DotnetCliError("dotnet command failed")
        
        with patch('builtins.print') as mock_print:
            result = main()
        
        mock_print.assert_called_with("Error: dotnet command failed")
        assert result == 3

    @patch('create_solution.main.validate_arguments')
    @patch('create_solution.main.parse_arguments')
    def test_main_unexpected_error(self, mock_parse, mock_validate):
        mock_args = MagicMock()
        mock_args.config = None  # Single mode
        mock_parse.return_value = mock_args
        mock_validate.side_effect = RuntimeError("Unexpected error")
        
        with patch('builtins.print') as mock_print:
            result = main()
        
        mock_print.assert_called_with("Unexpected error: Unexpected error")
        assert result == 4

    @patch('create_solution.main.create_solution')
    @patch('create_solution.main.resolve_all_dependencies') 
    @patch('create_solution.main.validate_arguments')
    @patch('create_solution.main.parse_arguments')
    def test_main_orchestration_success_message(self, mock_parse, mock_validate, mock_resolve, mock_create):
        mock_args = MagicMock()
        mock_args.config = None  # Single mode
        mock_args.output = 'MySolution.sln'
        mock_args.projects = ['project.csproj']
        mock_parse.return_value = mock_args
        
        resolved_projects = {'/abs/path/project.csproj', '/abs/path/dependency.csproj'}
        mock_resolve.return_value = resolved_projects
        
        with patch('builtins.print') as mock_print:
            result = main()
        
        # Should print success message
        mock_print.assert_called_with("Solution 'MySolution.sln' created successfully with 2 projects.")
        assert result == 0


class TestHandleSingleMode:
    @patch('create_solution.main.create_solution')
    @patch('create_solution.main.resolve_all_dependencies')
    def test_handle_single_mode_success(self, mock_resolve, mock_create):
        mock_resolve.return_value = {'/path/project1.csproj', '/path/project2.csproj'}
        
        with patch('builtins.print') as mock_print:
            result = handle_single_mode('test.sln', ['project1.csproj'])
        
        mock_resolve.assert_called_once_with(['project1.csproj'])
        mock_create.assert_called_once_with('test.sln', mock_resolve.return_value)
        mock_print.assert_called_with("Solution 'test.sln' created successfully with 2 projects.")
        assert result == 0


class TestHandleConfigMode:
    @patch('create_solution.main.create_solution')
    @patch('create_solution.main.resolve_all_dependencies')
    @patch('create_solution.main.ConfigFile')
    def test_handle_config_mode_success(self, mock_config_class, mock_resolve, mock_create):
        from create_solution.config_parser import SolutionConfig
        
        # Mock config file
        mock_config = MagicMock()
        mock_config.version = '1.0.0'
        mock_config.solutions = [
            SolutionConfig('web.sln', ['web.csproj']),
            SolutionConfig('api.sln', ['api.csproj'])
        ]
        mock_config_class.load_from_file.return_value = mock_config
        
        # Mock dependency resolution
        mock_resolve.side_effect = [
            {'/path/web.csproj', '/path/common.csproj'},
            {'/path/api.csproj'}
        ]
        
        with patch('builtins.print') as mock_print:
            result = handle_config_mode('config.json')
        
        # Verify config loading
        mock_config_class.load_from_file.assert_called_once_with('config.json')
        
        # Verify solutions were created
        assert mock_resolve.call_count == 2
        assert mock_create.call_count == 2
        
        # Check prints
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("Loaded configuration version 1.0.0 with 2 solutions" in call for call in print_calls)
        assert any("Generating solution: web.sln" in call for call in print_calls)
        assert any("Generating solution: api.sln" in call for call in print_calls)
        assert any("Batch generation completed: 2 solutions created with 3 total projects" in call for call in print_calls)
        
        assert result == 0

    @patch('create_solution.main.create_solution')
    @patch('create_solution.main.resolve_all_dependencies')
    @patch('create_solution.main.ConfigFile')
    def test_handle_config_mode_failure(self, mock_config_class, mock_resolve, mock_create):
        from create_solution.config_parser import SolutionConfig
        
        # Mock config file
        mock_config = MagicMock()
        mock_config.version = '1.0.0'
        mock_config.solutions = [
            SolutionConfig('test.sln', ['test.csproj'])
        ]
        mock_config_class.load_from_file.return_value = mock_config
        
        # Mock failure during solution creation
        mock_resolve.return_value = {'/path/test.csproj'}
        mock_create.side_effect = DotnetCliError("dotnet failed")
        
        with patch('builtins.print') as mock_print:
            result = handle_config_mode('config.json')
        
        # Should return error code and print failure message
        assert result == 3
        
        print_calls = [call[0][0] for call in mock_print.call_args_list]
        assert any("Failed to create 'test.sln': dotnet failed" in call for call in print_calls)

    @patch('create_solution.main.ConfigFile')
    def test_handle_config_mode_load_failure(self, mock_config_class):
        # Mock config loading failure
        mock_config_class.load_from_file.side_effect = InvalidProjectFileError("Invalid config")
        
        with pytest.raises(InvalidProjectFileError):
            handle_config_mode('invalid.json')
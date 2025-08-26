import pytest
from unittest.mock import patch, MagicMock
from create_solution.dependency_resolver import resolve_all_dependencies
from create_solution.exceptions import ProjectNotFoundError


class TestResolveDependencies:
    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file')
    @patch('create_solution.dependency_resolver.resolve_project_reference')
    def test_single_level_dependency(self, mock_resolve_ref, mock_parse, mock_validate):
        # A references B - should return {A, B}
        initial_projects = ["/path/to/ProjectA/ProjectA.csproj"]
        
        # Mock project A parsing
        mock_parse.side_effect = [
            ["../ProjectB/ProjectB.csproj"],  # ProjectA references
            []  # ProjectB references (no further deps)
        ]
        
        # Mock path resolution
        mock_resolve_ref.return_value = "/path/to/ProjectB/ProjectB.csproj"
        
        # Mock file existence
        mock_validate.return_value = True
        
        result = resolve_all_dependencies(initial_projects)
        
        expected = {
            "/path/to/ProjectA/ProjectA.csproj",
            "/path/to/ProjectB/ProjectB.csproj"
        }
        assert result == expected

    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file')
    @patch('create_solution.dependency_resolver.resolve_project_reference')
    def test_transitive_dependencies(self, mock_resolve_ref, mock_parse, mock_validate):
        # A → B → C should return {A, B, C}
        initial_projects = ["/path/ProjectA/ProjectA.csproj"]
        
        mock_parse.side_effect = [
            ["../ProjectB/ProjectB.csproj"],      # A references B
            ["../ProjectC/ProjectC.csproj"],      # B references C
            []                                    # C references nothing
        ]
        
        mock_resolve_ref.side_effect = [
            "/path/ProjectB/ProjectB.csproj",    # Resolve B from A
            "/path/ProjectC/ProjectC.csproj"     # Resolve C from B
        ]
        
        mock_validate.return_value = True
        
        result = resolve_all_dependencies(initial_projects)
        
        expected = {
            "/path/ProjectA/ProjectA.csproj",
            "/path/ProjectB/ProjectB.csproj", 
            "/path/ProjectC/ProjectC.csproj"
        }
        assert result == expected

    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file')
    @patch('create_solution.dependency_resolver.resolve_project_reference')
    def test_diamond_dependencies(self, mock_resolve_ref, mock_parse, mock_validate):
        # A → {B,C}, B → D, C → D should return {A, B, C, D} (D only once)
        initial_projects = ["/path/ProjectA/ProjectA.csproj"]
        
        mock_parse.side_effect = [
            ["../ProjectB/ProjectB.csproj", "../ProjectC/ProjectC.csproj"],  # A refs B,C
            ["../ProjectD/ProjectD.csproj"],     # B refs D
            ["../ProjectD/ProjectD.csproj"],     # C refs D (duplicate)
            []                                   # D refs nothing
        ]
        
        mock_resolve_ref.side_effect = [
            "/path/ProjectB/ProjectB.csproj",    # B from A
            "/path/ProjectC/ProjectC.csproj",    # C from A
            "/path/ProjectD/ProjectD.csproj",    # D from B
            "/path/ProjectD/ProjectD.csproj"     # D from C (duplicate path)
        ]
        
        mock_validate.return_value = True
        
        result = resolve_all_dependencies(initial_projects)
        
        expected = {
            "/path/ProjectA/ProjectA.csproj",
            "/path/ProjectB/ProjectB.csproj",
            "/path/ProjectC/ProjectC.csproj",
            "/path/ProjectD/ProjectD.csproj"
        }
        assert result == expected

    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file')
    @patch('create_solution.dependency_resolver.resolve_project_reference')
    def test_circular_dependency_handling(self, mock_resolve_ref, mock_parse, mock_validate):
        # A → B → A should handle gracefully without infinite loop
        initial_projects = ["/path/ProjectA/ProjectA.csproj"]
        
        mock_parse.side_effect = [
            ["../ProjectB/ProjectB.csproj"],     # A refs B
            ["../ProjectA/ProjectA.csproj"],     # B refs A (circular)
            # No more calls should happen due to cycle detection
        ]
        
        mock_resolve_ref.side_effect = [
            "/path/ProjectB/ProjectB.csproj",    # B from A  
            "/path/ProjectA/ProjectA.csproj"     # A from B (circular)
        ]
        
        mock_validate.return_value = True
        
        result = resolve_all_dependencies(initial_projects)
        
        expected = {
            "/path/ProjectA/ProjectA.csproj",
            "/path/ProjectB/ProjectB.csproj"
        }
        assert result == expected

    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file')
    @patch('create_solution.dependency_resolver.resolve_project_reference')
    @patch('create_solution.dependency_resolver.get_project_filename')
    def test_duplicate_detection_by_filename(self, mock_get_filename, mock_resolve_ref, mock_parse, mock_validate):
        # ProjectA.csproj in different dirs should be treated as same project
        initial_projects = ["/path1/ProjectA/ProjectA.csproj"]
        
        mock_parse.side_effect = [
            ["../ProjectB/ProjectB.csproj"],     # A refs B
            ["../../path2/ProjectA/ProjectA.csproj"]  # B refs different ProjectA
        ]
        
        mock_resolve_ref.side_effect = [
            "/path1/ProjectB/ProjectB.csproj",       # B from A
            "/path2/ProjectA/ProjectA.csproj"        # Different A from B
        ]
        
        mock_get_filename.side_effect = [
            "ProjectA.csproj",  # Original A
            "ProjectB.csproj",  # B
            "ProjectA.csproj"   # Different A (same filename)
        ]
        
        mock_validate.return_value = True
        
        result = resolve_all_dependencies(initial_projects)
        
        # Should only contain the original ProjectA path and ProjectB
        expected = {
            "/path1/ProjectA/ProjectA.csproj",
            "/path1/ProjectB/ProjectB.csproj"
        }
        assert result == expected

    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file') 
    @patch('create_solution.dependency_resolver.resolve_project_reference')
    def test_missing_referenced_project(self, mock_resolve_ref, mock_parse, mock_validate):
        # Should raise error when referenced project doesn't exist
        initial_projects = ["/path/ProjectA/ProjectA.csproj"]
        
        mock_parse.return_value = ["../ProjectB/ProjectB.csproj"]
        mock_resolve_ref.return_value = "/path/ProjectB/ProjectB.csproj"
        mock_validate.side_effect = [True, False]  # A exists, B doesn't
        
        with pytest.raises(ProjectNotFoundError) as exc_info:
            resolve_all_dependencies(initial_projects)
        
        assert "/path/ProjectB/ProjectB.csproj" in str(exc_info.value)

    @patch('create_solution.dependency_resolver.validate_project_exists')
    def test_missing_initial_project(self, mock_validate):
        # Should raise error when initial project doesn't exist
        initial_projects = ["/path/ProjectA/ProjectA.csproj"]
        mock_validate.return_value = False
        
        with pytest.raises(ProjectNotFoundError) as exc_info:
            resolve_all_dependencies(initial_projects)
        
        assert "/path/ProjectA/ProjectA.csproj" in str(exc_info.value)

    @patch('create_solution.dependency_resolver.validate_project_exists')
    @patch('create_solution.dependency_resolver.parse_project_file')
    def test_multiple_initial_projects(self, mock_parse, mock_validate):
        # Test with multiple starting projects
        initial_projects = [
            "/path/ProjectA/ProjectA.csproj",
            "/path/ProjectB/ProjectB.csproj"
        ]
        
        mock_parse.side_effect = [
            [],  # A has no deps
            []   # B has no deps  
        ]
        
        mock_validate.return_value = True
        
        result = resolve_all_dependencies(initial_projects)
        
        expected = {
            "/path/ProjectA/ProjectA.csproj",
            "/path/ProjectB/ProjectB.csproj"
        }
        assert result == expected
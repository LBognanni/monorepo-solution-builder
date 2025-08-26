import pytest
import json
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, mock_open
from create_solution.config_parser import ConfigFile, SolutionConfig
from create_solution.exceptions import InvalidProjectFileError


class TestSolutionConfig:
    def test_solution_config_creation(self):
        config = SolutionConfig("test.sln", ["project1.csproj", "project2.csproj"])
        assert config.name == "test.sln"
        assert config.projects == ["project1.csproj", "project2.csproj"]
        assert "test.sln" in repr(config)
        assert "2" in repr(config)


class TestConfigFile:
    def test_load_valid_config(self):
        config_data = {
            "version": "1.0.0",
            "solutions": [
                {
                    "name": "web.sln",
                    "projects": ["src/web/web.csproj", "src/common/common.csproj"]
                },
                {
                    "name": "api.sln", 
                    "projects": ["src/api/api.csproj"]
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            # Create dummy project files
            config_dir = Path(config_path).parent
            os.makedirs(config_dir / "src/web", exist_ok=True)
            os.makedirs(config_dir / "src/common", exist_ok=True) 
            os.makedirs(config_dir / "src/api", exist_ok=True)
            
            config = ConfigFile.load_from_file(config_path)
            
            assert config.version == "1.0.0"
            assert len(config.solutions) == 2
            
            # Check first solution
            solution1 = config.solutions[0]
            assert solution1.name == "web.sln"
            assert len(solution1.projects) == 2
            
            # Check second solution
            solution2 = config.solutions[1]
            assert solution2.name == "api.sln"
            assert len(solution2.projects) == 1
            
        finally:
            os.unlink(config_path)

    def test_load_config_file_not_found(self):
        with pytest.raises(FileNotFoundError) as exc_info:
            ConfigFile.load_from_file("nonexistent.json")
        
        assert "Configuration file not found" in str(exc_info.value)

    def test_load_invalid_json(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{ invalid json }')
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "Invalid JSON" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_config_missing_version(self):
        config_data = {
            "solutions": [{"name": "test.sln", "projects": ["project.csproj"]}]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "must contain 'version' field" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_config_missing_solutions(self):
        config_data = {"version": "1.0.0"}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "must contain 'solutions' field" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_config_invalid_version_type(self):
        config_data = {
            "version": 1.0,  # Should be string
            "solutions": [{"name": "test.sln", "projects": ["project.csproj"]}]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "'version' must be a string" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_config_solutions_not_array(self):
        config_data = {
            "version": "1.0.0",
            "solutions": "not an array"
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "'solutions' must be an array" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_config_empty_solutions(self):
        config_data = {
            "version": "1.0.0",
            "solutions": []
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "array cannot be empty" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_solution_missing_name(self):
        config_data = {
            "version": "1.0.0",
            "solutions": [
                {"projects": ["project.csproj"]}  # Missing name
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "must contain 'name' field" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_solution_invalid_name_extension(self):
        config_data = {
            "version": "1.0.0",
            "solutions": [
                {
                    "name": "invalid.txt",  # Should be .sln
                    "projects": ["project.csproj"]
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "must end with '.sln'" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_solution_missing_projects(self):
        config_data = {
            "version": "1.0.0", 
            "solutions": [
                {"name": "test.sln"}  # Missing projects
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "must contain 'projects' field" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_solution_empty_projects(self):
        config_data = {
            "version": "1.0.0",
            "solutions": [
                {
                    "name": "test.sln",
                    "projects": []  # Empty projects array
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "projects' array cannot be empty" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_project_invalid_extension(self):
        config_data = {
            "version": "1.0.0",
            "solutions": [
                {
                    "name": "test.sln",
                    "projects": ["invalid.txt"]  # Should be .csproj
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            with pytest.raises(InvalidProjectFileError) as exc_info:
                ConfigFile.load_from_file(config_path)
            
            assert "must end with '.csproj'" in str(exc_info.value)
        finally:
            os.unlink(config_path)

    def test_relative_path_resolution(self):
        config_data = {
            "version": "1.0.0",
            "solutions": [
                {
                    "name": "test.sln",
                    "projects": ["./src/project.csproj", "../other/project2.csproj"]
                }
            ]
        }
        
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            
            with open(config_path, 'w') as f:
                json.dump(config_data, f)
            
            config = ConfigFile.load_from_file(config_path)
            
            # Check that paths were resolved relative to config file
            solution = config.solutions[0]
            assert len(solution.projects) == 2
            
            # Paths should be absolute now
            for project_path in solution.projects:
                assert os.path.isabs(project_path)

    def test_config_file_repr(self):
        config_data = {
            "version": "2.0.0",
            "solutions": [
                {"name": "test.sln", "projects": ["project.csproj"]}
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            config_path = f.name
        
        try:
            config = ConfigFile.load_from_file(config_path)
            repr_str = repr(config)
            
            assert "2.0.0" in repr_str
            assert "1" in repr_str  # 1 solution
            
        finally:
            os.unlink(config_path)
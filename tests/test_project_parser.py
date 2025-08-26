import pytest
from unittest.mock import patch, mock_open
from create_solution.project_parser import parse_project_file
from create_solution.exceptions import InvalidProjectFileError


class TestParseProjectFile:
    def test_parse_project_with_references(self):
        csproj_content = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <ItemGroup>
    <ProjectReference Include="../ProjectB/ProjectB.csproj" />
    <ProjectReference Include="./ProjectC/ProjectC.csproj" />
    <ProjectReference Include="../../Common/Common.csproj" />
  </ItemGroup>
</Project>"""
        
        with patch("builtins.open", mock_open(read_data=csproj_content)):
            result = parse_project_file("test.csproj")
            
        expected = [
            "../ProjectB/ProjectB.csproj",
            "./ProjectC/ProjectC.csproj", 
            "../../Common/Common.csproj"
        ]
        assert result == expected

    def test_parse_project_no_references(self):
        csproj_content = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net6.0</TargetFramework>
  </PropertyGroup>
</Project>"""
        
        with patch("builtins.open", mock_open(read_data=csproj_content)):
            result = parse_project_file("test.csproj")
            
        assert result == []

    def test_parse_project_mixed_itemgroups(self):
        csproj_content = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <ItemGroup>
    <PackageReference Include="Newtonsoft.Json" Version="13.0.3" />
    <ProjectReference Include="../ProjectB/ProjectB.csproj" />
  </ItemGroup>
  <ItemGroup>
    <Reference Include="System.Data" />
    <ProjectReference Include="./ProjectC/ProjectC.csproj" />
  </ItemGroup>
</Project>"""
        
        with patch("builtins.open", mock_open(read_data=csproj_content)):
            result = parse_project_file("test.csproj")
            
        expected = [
            "../ProjectB/ProjectB.csproj",
            "./ProjectC/ProjectC.csproj"
        ]
        assert result == expected

    def test_parse_project_different_namespaces(self):
        csproj_content = """<?xml version="1.0" encoding="utf-8"?>
<Project xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ItemGroup>
    <ProjectReference Include="../ProjectB/ProjectB.csproj" />
  </ItemGroup>
</Project>"""
        
        with patch("builtins.open", mock_open(read_data=csproj_content)):
            result = parse_project_file("test.csproj")
            
        expected = ["../ProjectB/ProjectB.csproj"]
        assert result == expected

    def test_parse_project_malformed_xml(self):
        malformed_content = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <ItemGroup>
    <ProjectReference Include="../ProjectB/ProjectB.csproj"
  </ItemGroup>
</Project>"""
        
        with patch("builtins.open", mock_open(read_data=malformed_content)):
            with pytest.raises(InvalidProjectFileError) as exc_info:
                parse_project_file("test.csproj")
            
        assert "Invalid XML" in str(exc_info.value)

    def test_parse_project_file_not_found(self):
        with patch("builtins.open", side_effect=FileNotFoundError("File not found")):
            with pytest.raises(FileNotFoundError):
                parse_project_file("nonexistent.csproj")

    def test_parse_project_empty_file(self):
        with patch("builtins.open", mock_open(read_data="")):
            with pytest.raises(InvalidProjectFileError) as exc_info:
                parse_project_file("empty.csproj")
            
        assert "Invalid XML" in str(exc_info.value)

    def test_parse_project_self_closing_tags(self):
        csproj_content = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <ItemGroup>
    <ProjectReference Include="../ProjectB/ProjectB.csproj" />
    <ProjectReference Include="./ProjectC/ProjectC.csproj"/>
  </ItemGroup>
</Project>"""
        
        with patch("builtins.open", mock_open(read_data=csproj_content)):
            result = parse_project_file("test.csproj")
            
        expected = [
            "../ProjectB/ProjectB.csproj",
            "./ProjectC/ProjectC.csproj"
        ]
        assert result == expected
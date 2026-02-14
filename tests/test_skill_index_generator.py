"""Tests for the Skill Index Generator.

TDD tests for FR-001 through FR-011 and NFR-001 through NFR-003.
"""

import tempfile
from pathlib import Path

import pytest

from src.skill_index_generator import (
    generate_html,
    parse_skill_file,
    scan_skills_directory,
    Skill,
)


class TestSkill:
    """Tests for Skill data model."""

    def test_skill_has_name_and_description(self) -> None:
        """Skill should have name and description attributes."""
        skill = Skill(name="test-skill", description="A test skill")
        assert skill.name == "test-skill"
        assert skill.description == "A test skill"


class TestScanSkillsDirectory:
    """Tests for FR-001, FR-002, FR-003: Directory scanning."""

    def test_scan_finds_skill_folders_with_skill_md(self, tmp_path: Path) -> None:
        """FR-003: Should identify subdirectories containing SKILL.md."""
        # Create a skill folder with SKILL.md
        skill_dir = tmp_path / "test-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text("---\nname: Test\n---\n")

        # Create a folder without SKILL.md (should be ignored)
        other_dir = tmp_path / "other-folder"
        other_dir.mkdir()

        skills = scan_skills_directory(tmp_path)

        assert len(skills) == 1
        assert skills[0].name == "Test"

    def test_scan_returns_empty_list_for_empty_directory(self, tmp_path: Path) -> None:
        """Should return empty list when no skills found."""
        skills = scan_skills_directory(tmp_path)
        assert skills == []

    def test_scan_skips_files_in_root(self, tmp_path: Path) -> None:
        """Should only process directories, not files."""
        (tmp_path / "some-file.txt").write_text("content")

        skills = scan_skills_directory(tmp_path)
        assert skills == []


class TestParseSkillFile:
    """Tests for FR-004, FR-005, FR-006: YAML parsing."""

    def test_parse_extracts_name_and_description(self, tmp_path: Path) -> None:
        """FR-006: Should extract name and description from frontmatter."""
        skill_dir = tmp_path / "test-skill"
        skill_dir.mkdir()
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(
            "---\n"
            "name: Example Skill\n"
            "description: An example skill for testing.\n"
            "---\n"
            "# Content below frontmatter\n"
        )

        skill = parse_skill_file(skill_file)

        assert skill is not None
        assert skill.name == "Example Skill"
        assert skill.description == "An example skill for testing."

    def test_parse_uses_folder_name_as_fallback(self, tmp_path: Path) -> None:
        """FR-006: Should use folder name if 'name' field missing."""
        skill_dir = tmp_path / "fallback-skill"
        skill_dir.mkdir()
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(
            "---\n"
            "description: Has description but no name.\n"
            "---\n"
        )

        skill = parse_skill_file(skill_file)

        assert skill is not None
        assert skill.name == "fallback-skill"

    def test_parse_uses_default_description_if_missing(self, tmp_path: Path) -> None:
        """FR-006: Should use default description if missing."""
        skill_dir = tmp_path / "no-desc-skill"
        skill_dir.mkdir()
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(
            "---\n"
            "name: No Description\n"
            "---\n"
        )

        skill = parse_skill_file(skill_file)

        assert skill is not None
        assert skill.description == "No description provided."

    def test_parse_returns_none_for_malformed_yaml(self, tmp_path: Path) -> None:
        """FR-007, NFR-001: Should skip files with invalid YAML."""
        skill_dir = tmp_path / "bad-yaml"
        skill_dir.mkdir()
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(
            "---\n"
            "name: [unclosed\n"
            "---\n"
        )

        skill = parse_skill_file(skill_file)

        assert skill is None

    def test_parse_returns_none_for_missing_frontmatter(self, tmp_path: Path) -> None:
        """FR-007: Should skip files without frontmatter."""
        skill_dir = tmp_path / "no-frontmatter"
        skill_dir.mkdir()
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text("# Just content\nNo frontmatter here.\n")

        skill = parse_skill_file(skill_file)

        assert skill is None


class TestGenerateHtml:
    """Tests for FR-008, FR-009, FR-010, FR-011: HTML generation."""

    def test_generate_html_creates_valid_html5(self, tmp_path: Path) -> None:
        """FR-009: Output should be valid HTML5."""
        skills = [Skill(name="Test Skill", description="A test")]

        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        content = output_path.read_text()
        assert "<!DOCTYPE html>" in content
        assert "<html" in content
        assert "</html>" in content

    def test_generate_html_sorts_skills_alphabetically(self, tmp_path: Path) -> None:
        """FR-010: Skills should be sorted alphabetically by name."""
        skills = [
            Skill(name="Zebra Skill", description="Last"),
            Skill(name="Alpha Skill", description="First"),
            Skill(name="Middle Skill", description="Middle"),
        ]

        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        content = output_path.read_text()
        # Check that Alpha appears before Zebra in the output
        alpha_pos = content.find("Alpha Skill")
        zebra_pos = content.find("Zebra Skill")
        assert alpha_pos < zebra_pos

    def test_generate_html_includes_clickable_links(self, tmp_path: Path) -> None:
        """FR-011: Each entry should have clickable file:/// link."""
        skill_path = Path("C:/Users/User/.claude/skills/test-skill/SKILL.md")
        skills = [
            Skill(name="Test Skill", description="A test", path=skill_path)
        ]

        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        content = output_path.read_text()
        assert 'href="file:///' in content
        assert "Test Skill" in content
        assert "A test" in content

    def test_generate_html_includes_embedded_css(self, tmp_path: Path) -> None:
        """NFR-002: HTML should include embedded CSS for styling."""
        skills = [Skill(name="Test", description="Test")]

        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        content = output_path.read_text()
        assert "<style>" in content
        assert "</style>" in content

    def test_generate_html_handles_empty_skills_list(self, tmp_path: Path) -> None:
        """Should generate valid HTML even with no skills."""
        skills: list[Skill] = []

        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        content = output_path.read_text()
        assert "<!DOCTYPE html>" in content


class TestIntegration:
    """End-to-end tests for AC-01 through AC-04."""

    def test_happy_path_generates_index(self, tmp_path: Path) -> None:
        """AC-01: Happy path with 5 valid skills."""
        # Create 5 skill directories
        for i in range(5):
            skill_dir = tmp_path / f"skill-{i}"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                f"---\n"
                f"name: Skill {i}\n"
                f"description: Description for skill {i}.\n"
                f"---\n"
            )

        skills = scan_skills_directory(tmp_path)
        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        assert output_path.exists()
        content = output_path.read_text()
        # Check all 5 skills are present
        for i in range(5):
            assert f"Skill {i}" in content

    def test_missing_skill_md_is_ignored(self, tmp_path: Path) -> None:
        """AC-02: Folder without SKILL.md is ignored."""
        # Create a skill with SKILL.md
        skill_dir = tmp_path / "valid-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(
            "---\nname: Valid\n---\n"
        )

        # Create a folder without SKILL.md
        empty_dir = tmp_path / "empty-folder"
        empty_dir.mkdir()

        skills = scan_skills_directory(tmp_path)

        assert len(skills) == 1
        assert skills[0].name == "Valid"

    def test_malformed_yaml_is_skipped(self, tmp_path: Path) -> None:
        """AC-03: Malformed YAML doesn't crash the script."""
        # Valid skill
        valid_dir = tmp_path / "valid-skill"
        valid_dir.mkdir()
        (valid_dir / "SKILL.md").write_text(
            "---\nname: Valid\n---\n"
        )

        # Invalid YAML
        invalid_dir = tmp_path / "invalid-skill"
        invalid_dir.mkdir()
        (invalid_dir / "SKILL.md").write_text(
            "---\nname: [broken\n---\n"
        )

        skills = scan_skills_directory(tmp_path)

        assert len(skills) == 1
        assert skills[0].name == "Valid"

    def test_link_uses_file_uri(self, tmp_path: Path) -> None:
        """AC-04: Links should use file:/// URI format."""
        skill_dir = tmp_path / "test-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(
            "---\nname: Test Skill\n---\n"
        )

        skills = scan_skills_directory(tmp_path)
        output_path = tmp_path / "skill_index.html"
        generate_html(skills, output_path=output_path)

        content = output_path.read_text()
        # Verify file:/// URI is present
        assert "file:///" in content
        # Verify it points to SKILL.md
        assert "SKILL.md" in content
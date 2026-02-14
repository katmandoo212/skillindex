"""Skill Index Generator - Scans skills directory and generates HTML index.

Implements FR-001 through FR-011 and NFR-001 through NFR-003.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Skill:
    """Represents a Claude Code skill with metadata."""

    name: str
    description: str
    path: Path | None = None


def scan_skills_directory(root_dir: Path) -> list[Skill]:
    """Scan a directory for skill folders containing SKILL.md files.

    Args:
        root_dir: Root directory containing skill subdirectories.

    Returns:
        List of Skill objects parsed from found SKILL.md files.
    """
    skills: list[Skill] = []

    if not root_dir.exists():
        return skills

    for item in root_dir.iterdir():
        if not item.is_dir():
            continue

        skill_file = item / "SKILL.md"
        if skill_file.exists():
            skill = parse_skill_file(skill_file)
            if skill is not None:
                skills.append(skill)

    return skills


def parse_skill_file(skill_file: Path) -> Skill | None:
    """Parse YAML frontmatter from a SKILL.md file.

    Args:
        skill_file: Path to the SKILL.md file.

    Returns:
        Skill object if parsing succeeds, None otherwise.
    """
    try:
        content = skill_file.read_text(encoding="utf-8")
    except OSError:
        return None

    # Check for frontmatter delimiters
    if not content.startswith("---"):
        return None

    # Split by --- delimiters
    parts = content.split("---")
    if len(parts) < 3:
        return None

    # Parse YAML frontmatter (second part, index 1)
    frontmatter_str = parts[1].strip()

    try:
        frontmatter = yaml.safe_load(frontmatter_str)
    except yaml.YAMLError:
        return None

    if not isinstance(frontmatter, dict):
        return None

    # Extract name with fallback to folder name
    name = frontmatter.get("name")
    if not name:
        name = skill_file.parent.name

    # Extract description with fallback
    description = frontmatter.get("description", "No description provided.")

    return Skill(name=name, description=description, path=skill_file)


def generate_html(skills: list[Skill], output_path: Path) -> None:
    """Generate an HTML index file from a list of skills.

    Args:
        skills: List of Skill objects to include in the index.
        output_path: Path where the HTML file will be written.
    """
    # Sort skills alphabetically by name
    sorted_skills = sorted(skills, key=lambda s: s.name)

    # Build HTML content
    html_parts: list[str] = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="UTF-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
        "<title>Claude Code Skills Index</title>",
        "<style>",
        "body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }",
        "h1 { color: #333; border-bottom: 2px solid #4a90d9; padding-bottom: 10px; }",
        ".skill { margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 8px; background: #f9f9f9; }",
        ".skill-name { font-size: 1.2em; font-weight: bold; color: #4a90d9; }",
        ".skill-name a { color: #4a90d9; text-decoration: none; }",
        ".skill-name a:hover { text-decoration: underline; }",
        ".skill-description { margin-top: 8px; color: #666; }",
        ".count { color: #888; margin-bottom: 20px; }",
        "</style>",
        "</head>",
        "<body>",
        "<h1>Claude Code Skills Index</h1>",
        f'<p class="count">{len(sorted_skills)} skills found</p>',
    ]

    for skill in sorted_skills:
        html_parts.append('<div class="skill">')
        html_parts.append('<div class="skill-name">')

        if skill.path:
            # Convert path to file:/// URI
            file_uri = skill.path.as_posix()
            if not file_uri.startswith("/"):
                file_uri = "/" + file_uri
            html_parts.append(f'<a href="file://{file_uri}">{skill.name}</a>')
        else:
            html_parts.append(skill.name)

        html_parts.append("</div>")
        html_parts.append(f'<div class="skill-description">{skill.description}</div>')
        html_parts.append("</div>")

    html_parts.extend(
        [
            "</body>",
            "</html>",
        ]
    )

    # Write to file
    output_path.write_text("\n".join(html_parts), encoding="utf-8")


def main() -> None:
    """Main entry point for the Skill Index Generator.

    Scans the configured skills directory and generates an HTML index.
    """
    # FR-001: Hardcoded root directory path
    skills_dir = Path("C:/Users/User/.claude/skills")
    output_file = skills_dir / "skill_index.html"

    print(f"Scanning skills directory: {skills_dir}")

    skills = scan_skills_directory(skills_dir)
    print(f"Found {len(skills)} skills")

    generate_html(skills, output_file)
    print(f"Generated index: {output_file}")


if __name__ == "__main__":
    main()

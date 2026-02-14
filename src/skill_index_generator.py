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
    plugin: str | None = None  # Plugin name if part of a plugin, else None


def scan_skills_directory(root_dir: Path, plugin: str | None = None) -> list[Skill]:
    """Scan a directory for skill folders containing SKILL.md files.

    Args:
        root_dir: Root directory containing skill subdirectories.
        plugin: Optional plugin name to tag skills with.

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
                skill.plugin = plugin
                skills.append(skill)

    return skills


def scan_plugin_cache(cache_dir: Path) -> dict[str, list[Skill]]:
    """Scan the plugins cache directory for plugin skills.

    The expected structure is:
    <cache_dir>/<plugin_name>/<skill_folder>/<version>/skills/<skill_name>/SKILL.md
    where <skill_folder> matches the plugin name (e.g., claude-plugins-official/claude-code-setup)

    Args:
        cache_dir: Path to the plugins cache directory.

    Returns:
        Dictionary mapping plugin names to lists of Skill objects.
    """
    plugin_skills: dict[str, list[Skill]] = {}

    if not cache_dir.exists():
        return plugin_skills

    for plugin_dir in cache_dir.iterdir():
        if not plugin_dir.is_dir():
            continue

        # Check if this is a valid plugin directory with skills
        plugin_skills_list: list[Skill] = []

        # Look for <plugin_name> subdirectory first (skill folder)
        for skill_folder in plugin_dir.iterdir():
            if not skill_folder.is_dir():
                continue

            # Look for version subdirectories inside skill folder
            for version_dir in skill_folder.iterdir():
                if not version_dir.is_dir():
                    continue

                # Check for skills/ directory inside the version folder
                skills_dir = version_dir / "skills"
                if skills_dir.exists() and skills_dir.is_dir():
                    for skill_dir in skills_dir.iterdir():
                        if not skill_dir.is_dir():
                            continue
                        skill_file = skill_dir / "SKILL.md"
                        if skill_file.exists():
                            skill = parse_skill_file(skill_file)
                            if skill is not None:
                                skill.plugin = plugin_dir.name
                                plugin_skills_list.append(skill)

        if plugin_skills_list:
            plugin_skills[plugin_dir.name] = plugin_skills_list

    return plugin_skills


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


def generate_html(
    skills: list[Skill],
    plugin_skills: dict[str, list[Skill]] | None = None,
    output_path: Path | None = None,
) -> str | None:
    """Generate an HTML index file from a list of skills.

    Args:
        skills: List of Skill objects to include in the index.
        plugin_skills: Optional dict mapping plugin names to lists of Skill objects.
        output_path: Optional path where the HTML file will be written. If None, returns HTML string.

    Returns:
        HTML content as string (or None if output_path is provided).
    """
    # Separate skills with no plugin (base skills) from plugin skills
    base_skills = [s for s in skills if s.plugin is None]
    plugin_skills = plugin_skills or {}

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
        "h2 { color: #2c5282; margin-top: 30px; border-bottom: 1px solid #ddd; padding-bottom: 8px; }",
        "h2::before { content: 'plugin\\2728  '; font-style: italic; }",
        ".skill { margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 8px; background: #f9f9f9; }",
        ".skill-name { font-size: 1.2em; font-weight: bold; color: #4a90d9; }",
        ".skill-name a { color: #4a90d9; text-decoration: none; }",
        ".skill-name a:hover { text-decoration: underline; }",
        ".skill-description { margin-top: 8px; color: #666; }",
        ".count { color: #888; margin-bottom: 20px; }",
        ".plugin-section { margin-top: 30px; }",
        ".plugin-header { display: flex; align-items: center; gap: 8px; }",
        "</style>",
        "</head>",
        "<body>",
        "<h1>Claude Code Skills Index</h1>",
        f'<p class="count">{len(base_skills) + sum(len(s) for s in plugin_skills.values())} skills found</p>',
    ]

    # Base skills section (no plugin)
    if base_skills:
        html_parts.append('<div class="plugin-section">')
        html_parts.append('<div class="plugin-header"><h2>Claude Skills</h2></div>')
        # Sort base skills alphabetically
        for skill in sorted(base_skills, key=lambda s: s.name):
            html_parts.append('<div class="skill">')
            html_parts.append('<div class="skill-name">')
            if skill.path:
                file_uri = skill.path.as_posix()
                if not file_uri.startswith("/"):
                    file_uri = "/" + file_uri
                html_parts.append(f'<a href="file://{file_uri}">{skill.name}</a>')
            else:
                html_parts.append(skill.name)
            html_parts.append("</div>")
            html_parts.append(f'<div class="skill-description">{skill.description}</div>')
            html_parts.append("</div>")
        html_parts.append("</div>")

    # Plugin sections
    for plugin_name, plugin_skill_list in sorted(plugin_skills.items()):
        html_parts.append('<div class="plugin-section">')
        html_parts.append(f'<div class="plugin-header"><h2>{plugin_name}</h2></div>')
        # Sort plugin skills alphabetically
        for skill in sorted(plugin_skill_list, key=lambda s: s.name):
            html_parts.append('<div class="skill">')
            html_parts.append('<div class="skill-name">')
            if skill.path:
                file_uri = skill.path.as_posix()
                if not file_uri.startswith("/"):
                    file_uri = "/" + file_uri
                html_parts.append(f'<a href="file://{file_uri}">{skill.name}</a>')
            else:
                html_parts.append(skill.name)
            html_parts.append("</div>")
            html_parts.append(f'<div class="skill-description">{skill.description}</div>')
            html_parts.append("</div>")
        html_parts.append("</div>")

    html_parts.extend(
        [
            "</body>",
            "</html>",
        ]
    )

    html_content = "\n".join(html_parts)

    if output_path:
        output_path.write_text(html_content, encoding="utf-8")
        return None
    return html_content


def main() -> None:
    """Main entry point for the Skill Index Generator.

    Scans the configured skills directory and generates an HTML index.
    """
    # FR-001: Hardcoded root directory paths
    skills_dir = Path("C:/Users/User/.claude/skills")
    plugins_cache_dir = Path("C:/Users/User/.claude/plugins/cache")
    output_file = skills_dir / "skill_index.html"

    print(f"Scanning skills directory: {skills_dir}")

    # Scan base skills directory
    skills = scan_skills_directory(skills_dir)

    # Scan plugins cache for plugin skills
    print(f"Scanning plugins cache: {plugins_cache_dir}")
    plugin_skills = scan_plugin_cache(plugins_cache_dir)

    # Flatten plugin skills for display (with plugin info preserved)
    all_skills: list[Skill] = []
    for _plugin_name, plugin_skill_list in plugin_skills.items():
        all_skills.extend(plugin_skill_list)

    print(f"Found {len(skills)} base skills")
    print(f"Found {len(all_skills)} plugin skills across {len(plugin_skills)} plugins")

    generate_html(skills, plugin_skills, output_file)
    print(f"Generated index: {output_file}")


if __name__ == "__main__":
    main()

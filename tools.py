from pathlib import Path
IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".idea",
    ".vscode",
    "node_modules",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
}


def list_files(repo_path: str, max_files: int = 500) -> str:
    """
    List files and directories in a repository.
    Args:
        repo_path: Absolute path to the repository.
        max_files: Maximum number of files to return.
    Returns:
        A readable repository tree.
    """

    root = Path(repo_path).resolve()

    if not root.exists():
        return f"Error: repository does not exist: {repo_path}"

    if not root.is_dir():
        return f"Error: repository path is not a directory: {repo_path}"

    lines = [f"Repository: {root}"]
    file_count = 0

    for path in sorted(root.rglob("*")):

        # Skip ignored directories
        if any(part in IGNORED_DIRECTORIES for part in path.parts):
            continue

        if path.is_file():
            relative_path = path.relative_to(root)

            lines.append(str(relative_path))
            file_count += 1

            if file_count >= max_files:
                lines.append(
                    f"\n... output truncated at {max_files} files ..."
                )
                break

    if file_count == 0:
        lines.append("(No files found)")
    return "\n".join(lines)


def read_file(
    repo_path: str,
    file_path: str,
    max_chars: int = 20000,
) -> str:
    """
    Read a text file inside the selected repository.
    Args:
        repo_path: Absolute path to the repository root.
        file_path: Path to the file, relative to the repository root.
        max_chars: Maximum number of characters to return.
    Returns:
        File contents with line numbers.
    """

    root = Path(repo_path).resolve()

    if not root.exists():
        return f"Error: repository does not exist: {repo_path}"

    if not root.is_dir():
        return f"Error: repository path is not a directory: {repo_path}"

    target = (root / file_path).resolve()

    # Security check: make sure the file stays inside the repository.
    try:
        target.relative_to(root)
    except ValueError:
        return "Error: access denied. File is outside the repository."

    if not target.exists():
        return f"Error: file does not exist: {file_path}"

    if not target.is_file():
        return f"Error: path is not a file: {file_path}"

    try:
        content = target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"Error: file is not a supported UTF-8 text file: {file_path}"
    except PermissionError:
        return f"Error: permission denied: {file_path}"
    except OSError as e:
        return f"Error reading file: {e}"

    lines = content.splitlines()

    numbered_lines = [
        f"{i}: {line}"
        for i, line in enumerate(lines, start=1)
    ]

    result = "\n".join(numbered_lines)

    if len(result) > max_chars:
        result = result[:max_chars]
        result += (
            f"\n\n... output truncated at {max_chars} characters ..."
        )

    return f"File: {file_path}\n\n{result}"

def search_code(
    repo_path: str,
    query: str,
    max_results: int = 50,
) -> str:
    """
    Search text files in the repository for a query.

    Args:
        repo_path: Absolute path to the repository.
        query: Text to search for.
        max_results: Maximum number of matching lines to return.

    Returns:
        Matching files, line numbers, and lines of code.
    """

    root = Path(repo_path).resolve()

    if not root.exists():
        return f"Error: repository does not exist: {repo_path}"

    if not root.is_dir():
        return f"Error: repository path is not a directory: {repo_path}"

    if not query.strip():
        return "Error: search query cannot be empty."

    results = []

    for path in sorted(root.rglob("*")):

        if any(part in IGNORED_DIRECTORIES for part in path.parts):
            continue

        if not path.is_file():
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, PermissionError, OSError):
            continue

        for line_number, line in enumerate(
            content.splitlines(),
            start=1,
        ):
            if query.lower() in line.lower():

                relative_path = path.relative_to(root)

                results.append(
                    f"{relative_path}:{line_number}\n"
                    f"    {line.strip()}"
                )

                if len(results) >= max_results:
                    break

        if len(results) >= max_results:
            break

    if not results:
        return f'No matches found for "{query}".'

    output = [
        f'Search: "{query}"',
        f"Found {len(results)} matches:",
        "",
    ]

    for index, result in enumerate(results, start=1):
        output.append(f"{index}. {result}")
        output.append("")

    if len(results) >= max_results:
        output.append(
            f"... results truncated at {max_results} matches ..."
        )

    return "\n".join(output)

# if __name__ == "__main__":
#     repo = r"C:\Users\464_0968\OneDrive - Yokogawa Electric Corporation\Desktop\VM-ResearchRag/research-rag-assistant"

#     print(search_code(repo, "GPT"))
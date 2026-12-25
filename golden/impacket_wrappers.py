"""Install safe .py and non-colliding bare wrappers for Impacket scripts."""
import os
from pathlib import Path
import re
import shlex

MARKER = '# AttackBox Impacket wrapper'
DEFAULT_PATH_DIRS = (
    Path('/usr/local/sbin'),
    Path('/usr/local/bin'),
    Path('/usr/sbin'),
    Path('/usr/bin'),
    Path('/sbin'),
    Path('/bin'),
)
NAME_PATTERN = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')


def is_generated_wrapper(path: Path) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    try:
        content = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError):
        return False
    lines = content.splitlines()
    return len(lines) >= 2 and lines[0] == '#!/bin/sh' and lines[1] == MARKER


def install_wrappers(
    source_dir: Path = Path('/usr/bin'),
    target_dir: Path = Path('/usr/local/bin'),
    path_dirs: tuple[Path, ...] | None = None,
) -> dict[str, list[str]]:
    """Create executable sh wrappers calling /usr/bin/impacket-* by canonical path.

    Symlinks break Parrot/Debian impacket-* wrappers because they inspect
    `basename $0` and strip the `impacket-` prefix before appending `.py`.
    """
    dirs = DEFAULT_PATH_DIRS if path_dirs is None else path_dirs
    scripts = sorted(
        entry for entry in source_dir.iterdir()
        if entry.name.startswith('impacket-') and entry.is_file() and os.access(entry, os.X_OK)
    )
    if not scripts:
        raise RuntimeError(f'No executable impacket-* scripts found in {source_dir}')

    target_dir.mkdir(parents=True, exist_ok=True)
    created_py: list[str] = []
    created_bare: list[str] = []
    skipped_collisions: list[str] = []

    def is_occupied(candidate: str) -> bool:
        for directory in dirs:
            existing = directory / candidate
            if not existing.exists() and not existing.is_symlink():
                continue
            if directory == target_dir and is_generated_wrapper(existing):
                continue
            return True
        return False

    def write_wrapper(name: str, target_executable: Path) -> None:
        destination = target_dir / name
        destination.write_text(
            f'#!/bin/sh\n{MARKER}\nexec {shlex.quote(str(target_executable))} "$@"\n',
            encoding='utf-8',
        )
        destination.chmod(0o755)

    for script in scripts:
        name = script.name.removeprefix('impacket-')
        if not NAME_PATTERN.fullmatch(name):
            raise ValueError(f'Unexpected Impacket script name: {script.name}')
        if not name.endswith('.py'):
            py_name = f'{name}.py'
            if is_occupied(py_name):
                skipped_collisions.append(py_name)
            else:
                write_wrapper(py_name, script)
                created_py.append(py_name)
        if is_occupied(name):
            skipped_collisions.append(name)
        else:
            write_wrapper(name, script)
            created_bare.append(name)

    return {
        'created_py': created_py,
        'created_bare': created_bare,
        'skipped_collisions': skipped_collisions,
    }


if __name__ == '__main__':
    result = install_wrappers()
    print(
        f"Installed Impacket wrappers: {len(result['created_py'])} .py, "
        f"{len(result['created_bare'])} bare "
        f"(skipped {len(result['skipped_collisions'])} collisions: "
        f"{', '.join(result['skipped_collisions'])})"
    )

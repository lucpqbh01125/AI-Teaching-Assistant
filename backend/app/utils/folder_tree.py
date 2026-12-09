"""Cycle-safe folder tree traversal helpers shared across Folder, Trash, and FolderContent services."""

from collections import defaultdict, deque
from typing import Dict, Iterable, List, Optional, Sequence, Set, TypeVar

from models.folder import Folder

TFolder = TypeVar("TFolder", bound=Folder)


def build_children_map(folders: Sequence[TFolder]) -> Dict[Optional[int], List[TFolder]]:
    """Group folders by parent_id."""
    children_map: Dict[Optional[int], List[TFolder]] = defaultdict(list)
    for folder in folders:
        children_map[folder.parent_id].append(folder)
    return children_map


def collect_subtree_folders(
    root_folder_id: int, all_folders: Sequence[TFolder]
) -> List[TFolder]:
    """Return root folder and all recursive descendants in BFS order with cycle protection."""
    by_id = {f.id: f for f in all_folders}
    root = by_id.get(root_folder_id)
    if root is None:
        return []

    children_map = build_children_map(all_folders)
    result: List[TFolder] = []
    visited: Set[int] = set()
    queue = deque([root])
    while queue:
        current = queue.popleft()
        if current.id in visited:
            continue
        visited.add(current.id)
        result.append(current)
        for child in children_map.get(current.id, []):
            if child.id not in visited:
                queue.append(child)
    return result


def expand_descendant_folder_ids(
    root_ids: Iterable[int], all_folders: Sequence[Folder]
) -> Set[int]:
    """Expand a set of folder IDs to include every recursive descendant ID (cycle-safe)."""
    seed = set(root_ids)
    if not seed:
        return set()

    children_map: Dict[Optional[int], List[int]] = defaultdict(list)
    for folder in all_folders:
        children_map[folder.parent_id].append(folder.id)

    expanded: Set[int] = set()
    queue = deque(seed)
    while queue:
        fid = queue.popleft()
        if fid in expanded:
            continue
        expanded.add(fid)
        for child_id in children_map.get(fid, []):
            if child_id not in expanded:
                queue.append(child_id)
    return expanded

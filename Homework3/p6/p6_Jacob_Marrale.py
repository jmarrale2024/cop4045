"""Model university storage and run examples and unit tests when executed.

Run everything with ``python p6_Jacob_Marrale.py``. To run only the tests,
use ``python -m unittest -v p6_Jacob_Marrale``.
"""

from __future__ import annotations

import unittest


class Entry:
    """Represent a named storage entry with an optional parent entry."""

    def __init__(self, name: str, parent: Entry | None = None) -> None:
        """Store the name and parent; a root entry has no parent."""
        self.name: str = name
        self._parent: Entry | None = parent

    def parent(self) -> Entry | None:
        """Return the parent entry, or None for a root entry."""
        return self._parent

    def size(self) -> int:
        """Return storage usage in bytes, as implemented by a subclass."""
        raise NotImplementedError("Subclasses must implement size().")

    def absolute_path(self) -> list[Entry]:
        """Recursively return entries from this entry through its root."""
        parent = self.parent()
        if parent is None:
            return [self]
        return [self] + parent.absolute_path()


class File(Entry):
    """Represent a file with a nonnegative storage size in bytes."""

    def __init__(
        self, name: str, bytes_used: int, parent: Entry | None = None
    ) -> None:
        """Initialize a file, raising ValueError for a negative size."""
        super().__init__(name, parent)
        if bytes_used < 0:
            raise ValueError("bytes_used must be nonnegative")
        self.bytes_used: int = bytes_used

    def size(self) -> int:
        """Return the number of bytes used by this file."""
        return self.bytes_used


class Folder(Entry):
    """Represent a folder containing files and other folders."""

    def __init__(self, name: str, parent: Entry | None = None) -> None:
        """Initialize an empty folder with an optional parent."""
        super().__init__(name, parent)
        self._children: list[Entry] = []

    def add(self, entry: Entry) -> None:
        """Append a child and set its parent to this folder.

        Entries are assumed to form a tree with no cycles; add each child
        to only one folder.
        """
        self._children.append(entry)
        entry._parent = self

    def children(self) -> tuple[Entry, ...]:
        """Return an immutable snapshot of the immediate children."""
        return tuple(self._children)

    def size(self) -> int:
        """Sum child sizes polymorphically, including nested folders."""
        return sum(child.size() for child in self._children)


def find_large_files(entry: Entry, minimum_size: int) -> list[File]:
    """Recursively return files using at least minimum_size bytes.

    For a File, return [entry] if it meets the threshold, or [] otherwise.
    For a Folder, search every child recursively, returning matching files
    in depth-first insertion order. An empty folder returns []. Other Entry
    types raise TypeError because their contents are unspecified.
    """
    if isinstance(entry, File):
        return [entry] if entry.size() >= minimum_size else []
    if isinstance(entry, Folder):
        matches: list[File] = []
        for child in entry.children():
            matches.extend(find_large_files(child, minimum_size))
        return matches
    raise TypeError("entry must be a File or Folder")


# testif function used to test all parts
def testif(
    b: bool, testname: str, msgOK: str = "", msgFailed: str = ""
) -> bool:
    """Function used for testing.
    param b: boolean, normally a tested condition: true if test passed, false
    otherwise
    param testname: the test name
    param msgOK: string to be printed if param b==True ( test condition true)
    param msgFailed: string to be printed if param b==False
    returns b
    """
    if b:
        print("Success: "+ testname + "; " + msgOK)
    else:
        print("Failed: "+ testname + "; " + msgFailed)
    return b


def build_example_hierarchy() -> tuple[Folder, File]:
    """Return a sample root and its deepest file for parts f and g.

    university/
        readme.txt (128 bytes)
        coursework/
            syllabus.pdf (512 bytes)
            cop4045/
                report.pdf (2048 bytes)
                projects/
                    data.bin (4096 bytes)
    """
    university = Folder("university")
    coursework = Folder("coursework")
    course = Folder("cop4045")
    projects = Folder("projects")
    data = File("data.bin", 4096)

    university.add(File("readme.txt", 128))
    university.add(coursework)
    coursework.add(File("syllabus.pdf", 512))
    coursework.add(course)
    course.add(File("report.pdf", 2048))
    course.add(projects)
    projects.add(data)
    return university, data


def demonstrate() -> None:
    """Demonstrate polymorphic sizes, two thresholds, and recursive paths."""
    university, data = build_example_hierarchy()

    # The base-class interface dispatches to Folder.size(), then each
    # child's overridden size(), without checking whether it is a folder.
    entry: Entry = university
    print(f"Total size of {entry.name}: {entry.size()} bytes")
    for threshold in (1024, 4096):
        matches = find_large_files(entry, threshold)
        print(f"Files at least {threshold} bytes: {[file.name for file in matches]}")

    path = data.absolute_path()
    print(f"Absolute path of {data.name} (current entry to root):")
    print([item.name for item in path])
    print(f"Root path: {[item.name for item in university.absolute_path()]}")


class TestEntryHierarchy(unittest.TestCase):
    """Test the entry hierarchy using unittest and the required testif."""

    def setUp(self) -> None:
        """Build a fresh tree with direct, nested, empty, and zero-byte entries."""
        self.root = Folder("root")
        self.nested = Folder("nested")
        self.deep = Folder("deep")
        self.empty = Folder("empty")
        self.zero = File("zero.txt", 0)
        self.small = File("small.txt", 100)
        self.large = File("large.bin", 1000)
        self.largest = File("largest.bin", 2000)
        self.root.add(self.zero)
        self.root.add(self.small)
        self.root.add(self.nested)
        self.root.add(self.empty)
        self.nested.add(self.large)
        self.nested.add(self.deep)
        self.deep.add(self.largest)

    def test_file_below_threshold(self) -> None:
        """A file smaller than the threshold produces no matches."""
        self.assertTrue(testif(find_large_files(self.small, 101) == [],
                               "file below threshold"))

    def test_file_at_threshold(self) -> None:
        """A file equal to the threshold is included."""
        self.assertTrue(testif(find_large_files(self.small, 100) == [self.small],
                               "file at threshold"))

    def test_file_above_threshold(self) -> None:
        """A file larger than the threshold is included."""
        self.assertTrue(testif(find_large_files(self.small, 99) == [self.small],
                               "file above threshold"))

    def test_recursive_search(self) -> None:
        """A folder search includes matching files at different depths."""
        self.assertTrue(testif(
            find_large_files(self.root, 1000) == [self.large, self.largest],
            "recursive folder search"))

    def test_search_from_nested_folder(self) -> None:
        """A search stays within the supplied folder's subtree."""
        self.assertTrue(testif(
            find_large_files(self.deep, 0) == [self.largest],
            "search nested subtree"))

    def test_no_matching_files(self) -> None:
        """A threshold above every file size produces no matches."""
        self.assertTrue(testif(find_large_files(self.root, 2001) == [],
                               "no matching files"))

    def test_empty_folder(self) -> None:
        """An empty folder has no matching files and uses zero bytes."""
        self.assertTrue(testif(
            find_large_files(self.empty, 0) == [] and self.empty.size() == 0,
            "empty folder"))

    def test_zero_threshold(self) -> None:
        """A zero threshold includes all files, including zero-byte files."""
        self.assertTrue(testif(
            find_large_files(self.root, 0)
            == [self.zero, self.small, self.large, self.largest],
            "zero threshold"))

    def test_root_absolute_path(self) -> None:
        """The root's path contains only the root itself."""
        self.assertTrue(testif(self.root.absolute_path() == [self.root],
                               "root absolute path"))

    def test_file_absolute_path(self) -> None:
        """A nested file's path contains original objects, in reverse ancestry."""
        self.assertTrue(testif(
            self.largest.absolute_path()
            == [self.largest, self.deep, self.nested, self.root],
            "nested file absolute path"))

    def test_folder_absolute_path(self) -> None:
        """A nested folder's path also ends at the root."""
        self.assertTrue(testif(
            self.deep.absolute_path() == [self.deep, self.nested, self.root],
            "nested folder absolute path"))

    def test_constructor_parent(self) -> None:
        """Constructors preserve explicit parents, and roots default to None."""
        folder = Folder("folder", self.root)
        file = File("file", 10, folder)
        self.assertTrue(testif(
            self.root.parent() is None and folder.parent() is self.root
            and file.parent() is folder
            and file.absolute_path() == [file, folder, self.root],
            "constructor parents"))

    def test_standalone_file_path(self) -> None:
        """A file without a parent has a one-entry path."""
        file = File("standalone.txt", 1)
        self.assertTrue(testif(file.absolute_path() == [file],
                               "standalone file absolute path"))

    def test_children_and_parent(self) -> None:
        """Children are returned as a tuple and add assigns their parent."""
        self.assertTrue(testif(
            self.root.children() == (self.zero, self.small, self.nested, self.empty)
            and self.nested.parent() is self.root,
            "children tuple and assigned parent"))

    def test_polymorphic_size(self) -> None:
        """The Entry interface supports both file and recursive folder sizes."""
        entries: list[Entry] = [self.small, self.nested, self.root]
        self.assertTrue(testif([entry.size() for entry in entries]
                               == [100, 3000, 3100], "polymorphic sizes"))

    def test_negative_file_size(self) -> None:
        """Negative byte counts are rejected."""
        with self.assertRaises(ValueError) as caught:
            File("invalid.txt", -1)
        self.assertTrue(testif(isinstance(caught.exception, ValueError),
                               "negative size rejected"))

    def test_example_hierarchy(self) -> None:
        """Verify the demonstration's total, two thresholds, and deepest path."""
        root, data = build_example_hierarchy()
        self.assertTrue(testif(root.size() == 6784, "example total size"))
        self.assertTrue(testif(
            [file.name for file in find_large_files(root, 1024)]
            == ["report.pdf", "data.bin"], "example 1024-byte threshold"))
        self.assertTrue(testif(find_large_files(root, 4096) == [data],
                               "example 4096-byte threshold"))
        self.assertTrue(testif(
            [entry.name for entry in data.absolute_path()]
            == ["data.bin", "projects", "cop4045", "coursework", "university"],
            "example absolute path"))


if __name__ == "__main__":
    demonstrate()
    unittest.main(verbosity=2)
    
"""LangChain adapters for files capabilities."""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def create_folder(folder_name: str) -> str:
    """Create a new folder on the Desktop.

    Args:
        folder_name: Name of the folder to create.
    """
    from dobby.capabilities import files

    files.create_folder_on_desktop(folder_name)
    return f"Created folder '{folder_name}' on the Desktop."


@tool
def open_folder(folder_name: str) -> str:
    """Open a specific folder that is on the Desktop.

    Args:
        folder_name: Name of the folder to open.
    """
    from dobby.capabilities import files

    files.open_specific_folder(folder_name)
    return f"Opened folder '{folder_name}'."


@tool
def search_file(filename: str, root_directory: str = "C:\\") -> str:
    """Search for a file on the local filesystem.

    Args:
        filename: The name of the file to search for.
        root_directory: The directory to start searching from. Defaults to C:\\.
    """
    from dobby.capabilities import files

    files.search_local_files(filename, root_directory)
    return f"Searched for '{filename}' starting from '{root_directory}'."


@tool
def read_pdf(pdf_path: str, start_page: int = 1, end_page: int | None = None) -> str:
    """Read a PDF file aloud.

    Args:
        pdf_path: Full file path to the PDF.
        start_page: Page number to start reading from (default 1).
        end_page: Page number to stop reading at (optional, reads to end if not specified).
    """
    from dobby.capabilities import documents

    documents.read_pdf(pdf_path, start_page, end_page)
    return f"Read PDF from page {start_page}."

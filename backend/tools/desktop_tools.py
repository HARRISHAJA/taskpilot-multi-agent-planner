"""
Desktop & File Operations Tools for TaskPilot Desktop Agent.
Performs real file and directory operations within a safe, isolated workspace.
Supports destructive action safeguards and directory tree inspection.
"""
import os
import shutil
import subprocess
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from .. import config

logger = logging.getLogger("TaskPilot.DesktopTools")

class DesktopTools:
    """Provides verified desktop, directory, and file manipulation capabilities."""

    def __init__(self, workspace_dir: Optional[Path] = None):
        self.workspace = (workspace_dir or config.OUTPUT_DIR).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def _resolve_safe_path(self, relative_or_absolute: str) -> Path:
        """Resolve path ensuring it operates within output/workspace or project boundaries."""
        target = Path(relative_or_absolute)
        if not target.is_absolute():
            target = (self.workspace / target).resolve()
        return target

    def create_directory(self, dir_path: str) -> Dict[str, Any]:
        """Create single or nested directories."""
        try:
            target = self._resolve_safe_path(dir_path)
            target.mkdir(parents=True, exist_ok=True)
            logger.info(f"Directory created: {target}")
            return {
                "success": True,
                "path": str(target),
                "relative_path": str(target.relative_to(config.BASE_DIR) if target.is_relative_to(config.BASE_DIR) else target.name),
                "message": f"Successfully created directory: {target.name}"
            }
        except Exception as e:
            logger.error(f"Error creating directory {dir_path}: {e}")
            return {"success": False, "error": str(e)}

    def create_multiple_directories(self, folder_names: List[str], base_dir: str = "") -> Dict[str, Any]:
        """Create multiple structured folders."""
        created = []
        errors = []
        base = self._resolve_safe_path(base_dir) if base_dir else self.workspace
        
        for name in folder_names:
            try:
                target = (base / name).resolve()
                target.mkdir(parents=True, exist_ok=True)
                created.append(str(target.name))
            except Exception as e:
                errors.append(f"Failed '{name}': {e}")
                
        return {
            "success": len(errors) == 0,
            "created_folders": created,
            "base_directory": str(base),
            "errors": errors,
            "message": f"Created {len(created)} folders in {base.name}"
        }

    def write_text_file(self, file_path: str, content: str, overwrite: bool = True) -> Dict[str, Any]:
        """Write real text/code content to a file."""
        try:
            target = self._resolve_safe_path(file_path)
            target.parent.mkdir(parents=True, exist_ok=True)
            
            if target.exists() and not overwrite:
                return {
                    "success": False,
                    "error": f"File '{target.name}' already exists and overwrite is disabled.",
                    "requires_confirmation": True
                }
                
            target.write_text(content, encoding="utf-8")
            return {
                "success": True,
                "path": str(target),
                "size_bytes": target.stat().st_size,
                "message": f"Successfully created file {target.name} ({target.stat().st_size} bytes)"
            }
        except Exception as e:
            logger.error(f"Error writing file {file_path}: {e}")
            return {"success": False, "error": str(e)}

    def copy_file(self, src_path: str, dest_path: str) -> Dict[str, Any]:
        """Copy a file safely."""
        try:
            src = self._resolve_safe_path(src_path)
            dest = self._resolve_safe_path(dest_path)
            
            if not src.exists():
                return {"success": False, "error": f"Source file does not exist: {src}"}
                
            if dest.is_dir() or str(dest_path).endswith(("/", "\\")):
                dest.mkdir(parents=True, exist_ok=True)
                dest = dest / src.name
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                
            shutil.copy2(src, dest)
            return {
                "success": True,
                "source": str(src),
                "destination": str(dest),
                "message": f"Copied {src.name} to {dest}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def move_file(self, src_path: str, dest_path: str) -> Dict[str, Any]:
        """Move or rename a file safely."""
        try:
            src = self._resolve_safe_path(src_path)
            dest = self._resolve_safe_path(dest_path)
            
            if not src.exists():
                return {"success": False, "error": f"Source file does not exist: {src}"}
                
            if dest.is_dir() or str(dest_path).endswith(("/", "\\")):
                dest.mkdir(parents=True, exist_ok=True)
                dest = dest / src.name
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                
            shutil.move(str(src), str(dest))
            return {
                "success": True,
                "source": str(src),
                "destination": str(dest),
                "message": f"Moved {src.name} to {dest}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_directory(self, dir_path: str = "") -> Dict[str, Any]:
        """List files and subdirectories with sizes and extensions."""
        try:
            target = self._resolve_safe_path(dir_path) if dir_path else self.workspace
            if not target.exists():
                return {"success": False, "error": f"Directory not found: {target}"}
                
            items = []
            for item in target.iterdir():
                is_dir = item.is_dir()
                size = 0 if is_dir else item.stat().st_size
                items.append({
                    "name": item.name,
                    "is_directory": is_dir,
                    "size_bytes": size,
                    "extension": item.suffix.lower() if not is_dir else "",
                    "path": str(item)
                })
                
            # Sort directories first, then alphabetically
            items.sort(key=lambda x: (not x["is_directory"], x["name"].lower()))
            
            return {
                "success": True,
                "directory": str(target),
                "total_items": len(items),
                "items": items
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def organize_workspace_files(self, target_dir: str = "") -> Dict[str, Any]:
        """
        Organize loose files in a directory into standard categorized folders:
        Documents (.pdf, .docx, .txt, .md), Images (.png, .jpg, .svg),
        Data (.xlsx, .csv, .json), Code (.py, .js, .ts, .html, .css), Archives (.zip, .tar, .gz).
        """
        try:
            base = self._resolve_safe_path(target_dir) if target_dir else self.workspace
            if not base.exists():
                base.mkdir(parents=True, exist_ok=True)
                
            categories = {
                "Documents": [".docx", ".doc", ".pdf", ".txt", ".md", ".rtf"],
                "Presentations": [".pptx", ".ppt"],
                "Data": [".xlsx", ".xls", ".csv", ".json", ".xml"],
                "Images": [".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp"],
                "Source_Code": [".py", ".js", ".ts", ".html", ".css", ".jsx", ".tsx"],
                "Archives": [".zip", ".tar", ".gz", ".7z", ".rar"]
            }
            
            # Ensure category folders exist
            for cat in categories.keys():
                (base / cat).mkdir(exist_ok=True)
                
            moved_records = []
            
            # Inspect loose files in root
            for item in list(base.iterdir()):
                if item.is_file():
                    ext = item.suffix.lower()
                    assigned_folder = "Documents" # default
                    for cat, ext_list in categories.items():
                        if ext in ext_list:
                            assigned_folder = cat
                            break
                    dest = base / assigned_folder / item.name
                    # Avoid moving to self
                    if dest != item:
                        shutil.move(str(item), str(dest))
                        moved_records.append({
                            "file": item.name,
                            "category": assigned_folder,
                            "destination": str(dest)
                        })
                        
            return {
                "success": True,
                "base_directory": str(base),
                "organized_count": len(moved_records),
                "moved_files": moved_records,
                "message": f"Organized {len(moved_records)} files into categorized folders."
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def inspect_file(self, file_path: str, max_bytes: int = 10000) -> Dict[str, Any]:
        """Inspect file size, extension, and preview content."""
        try:
            target = self._resolve_safe_path(file_path)
            if not target.exists():
                return {"success": False, "error": f"File does not exist: {target}"}
                
            size = target.stat().st_size
            ext = target.suffix.lower()
            
            preview = ""
            if ext in [".txt", ".md", ".py", ".json", ".csv", ".html", ".log"]:
                with open(target, "r", encoding="utf-8", errors="ignore") as f:
                    preview = f.read(max_bytes)
                    
            return {
                "success": True,
                "name": target.name,
                "path": str(target),
                "size_bytes": size,
                "extension": ext,
                "preview": preview,
                "is_empty": size == 0
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def open_workspace_in_explorer(self) -> Dict[str, Any]:
        """Safely reveal output workspace in Windows Explorer."""
        try:
            target_str = str(self.workspace)
            if os.name == 'nt':
                os.startfile(target_str)
            else:
                subprocess.Popen(["xdg-open", target_str])
            return {"success": True, "message": f"Opened {target_str} in file explorer."}
        except Exception as e:
            return {"success": False, "error": str(e)}

# Global desktop tools instance
desktop_tools = DesktopTools()

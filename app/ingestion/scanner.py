import hashlib
import subprocess
from pathlib import Path

# Folders we don't want to index
IGNORE_DIRS={
    ".git",".venv","venv","__pycache__", "node_modules",
    "target", "build", "dist", ".idea", ".vscode"
}

#read on the relevent files to our target languages+docs
SUPPORTED_EXTENTIONS={
    ".py":"python",
    ".java":"java",
    ".md":"markdown",
}

def compute_hash(content:str)   ->str:
    """Create a unique SHA-256 fingerprint for file content."""
    #This line converts text into bytes, calculates its SHA-256 hash, converts that hash into a 64-character hexadecimal string, and returns it.
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def clone_github_repo(repo_url: str,dest_dir: str="data/repos") -> Path:
     """Shallow-clone a GitHub repo (--depth 1 downloads only the latest code, not full history)."""
     repo_name=repo_url.rstrip("/").split("/")[-1].replace(".git","")
     repo_path=Path(dest_dir)/repo_name

     if repo_path.exists():
        print(f"[Scanner] Repo already exists locally at: {repo_path}")
        return repo_path

     repo_path.parent.mkdir(parents=True,exist_ok=True)
     print(f"[Scanner] Cloning {repo_url}...")
     #subprocess.run() allows Python to execute external commands.
     #performs a shallow clone.
     subprocess.run(
         ["git","clone","--depth","1",repo_url,str(repo_path)],
         check=True
     )

     return repo_path

def scan_codebase(source: str) -> list[dict]:
     """Scan a local folder path OR a GitHub URL and return clean file records."""
     if source.startswith(("http://","https://")):
         root_path=clone_github_repo(source)
     else:
         root_path =Path(source).resolve()

     if not root_path.exists():
         raise FileNotFoundError(f"Path not fount : {root_path}")

     scanned_files=[]

     for file_path in root_path.rglob("*"):
        # Skip directories and ignored folders
        if file_path.is_dir() or any(part in IGNORE_DIRS for part in file_path.parts):
            continue

        ext=file_path.suffix.lower()
        if ext not in SUPPORTED_EXTENTIONS:
            continue

        try:
            content=file_path.read_text(encoding="utf-8")
        except(UnicodeDecodeError,PermissionError):
            continue # Skip binary or unreadable files

        scanned_files.append({
            "file_path":str(file_path.relative_to(root_path)),
            "language":SUPPORTED_EXTENTIONS[ext],
            "hash":compute_hash(content),
            "content":content,
        })

     return scanned_files

if __name__ == "__main__":
    # Test 1: Scan your own local codelens folder
    target = "."
    # Test 2 (Uncomment to test a real GitHub repo):
    target = "https://github.com/spring-projects/spring-petclinic"

    files = scan_codebase(target)
    print(f"\nScanned {len(files)} clean files from '{target}':")
    for f in files[:10]:
        print(f"  - [{f['language']}] {f['file_path']} (hash: {f['hash'][:8]}...)")


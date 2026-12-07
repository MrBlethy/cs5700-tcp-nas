from pathlib import Path
import protocol
STORAGE_DIR = Path(__file__).resolve().parent / "storage"

#------------------------------------------------ LIST ------------------------------------------------------------#
def list_files(storage_dir):
    files = [path.name 
            for path in  storage_dir.iterdir()
            if path.is_file()
            ]
    return {
        "status": "success",
        "files": files 
        }

#------------------------------------------------ DOWNLOAD --------------------------------------------------------#
def download_file(storage_dir, filename):

    # Validate the requested filename
    if not isinstance(filename, str) or not filename or Path(filename).name != filename:
        return {
            "status": "ERROR",
            "code": "INVALID_FILENAME"
        }

    # Locate the file in the storage directory
    file_path = storage_dir / filename

    # Check whether the file exists
    if not file_path.is_file() or file_path.is_symlink():
        return {
            "status": "ERROR",
            "code": "FILE_NOT_FOUND"
        }

    # Retrieve the file size
    file_size = file_path.stat().st_size

    return {
        "status": "SUCCESS",
        "filename": filename,
        "size": file_size
    }

#-------------------------------------------- UPLOAD ------------------------------------------------------------#
def upload_file(storage_dir, filename, file_size, clientSocket):

    if (not isinstance(filename, str)
            or not filename
            or filename in (".", "..")
            or Path(filename).name != filename):
        return {"status": "ERROR", "code": "INVALID_FILENAME"}

    if type(file_size) is not int or file_size < 0:
        return {"status": "ERROR", "code": "INVALID_FILE_SIZE"}

    file_path = storage_dir / filename

    if file_path.exists() or file_path.is_symlink():
        return {"status": "ERROR", "code": "FILE_ALREADY_EXISTS"}

    # Tell the client the server is ready
    protocol.send_json(clientSocket, {"status": "READY"})

    remaining = file_size

    with open(file_path, "xb") as file:
        while remaining > 0:
            chunk = protocol.recv_exact(clientSocket, min(4096, remaining))
            file.write(chunk)
            remaining -= len(chunk)

    return {
        "status": "SUCCESS",
        "filename": filename,
        "size": file_size
    }

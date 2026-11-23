import argparse
import client

def main():
    parser = argparse.ArgumentParser(description="TCP NAS Client")

    parser.add_argument(
        "operation",
        choices=["LIST", "DOWNLOAD", "UPLOAD"]
    )

    parser.add_argument(
        "filename",
        nargs="?"
    )

    args = parser.parse_args()

    # Construct request
    request = {"operation": args.operation}

    # DOWNLOAD and UPLOAD require a filename
    if args.operation in ("DOWNLOAD", "UPLOAD"):
        if args.filename is None:
            parser.error(f"{args.operation} requires a filename")

        request["filename"] = args.filename

    # Delegate request processing to client.py
    client.execute_request(request)


if __name__ == "__main__":
    main()

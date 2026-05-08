from business_gateway.data.seed import BOOKS


def list_books() -> list[dict[str, str]]:
    return [
        {
            "id": book["id"],
            "title": book["title"],
            "author": book["author"],
            "source": book["source"],
        }
        for book in BOOKS
    ]

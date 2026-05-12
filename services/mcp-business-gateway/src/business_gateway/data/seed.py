BOOKS = [
    {
        "id": "bookinfo-0",
        "book_id": 0,
        "title": "The Comedy of Errors",
        "author": "William Shakespeare",
        "language": "English",
        "pages": 200,
        "publisher": "PublisherA",
        "isbn": "123-1234567890",
        "ratings": [
            {"stars": 5, "reviewer": "Reviewer1", "version": "v2"},
            {"stars": 4, "reviewer": "Reviewer2", "version": "v3"},
        ],
        "reviews": [
            "Great pacing and a clear Bookinfo demo signal.",
            "Good product details with useful review context.",
            "A lightweight classic that works well for service demos.",
        ],
        "source": "seed",
    },
    {
        "id": "legacy-bookinfo",
        "book_id": 1,
        "title": "Bookinfo Legacy Item",
        "author": "Istio Sample",
        "language": "English",
        "pages": 180,
        "publisher": "Istio Samples",
        "isbn": "bookinfo-legacy",
        "ratings": [
            {"stars": 4, "reviewer": "LegacyReviewer", "version": "v1"},
        ],
        "reviews": [
            "Stable legacy Bookinfo data for fallback.",
            "Neutral but reliable demonstration content.",
        ],
        "source": "legacy",
    },
]


def find_book(book_id: int | str | None):
    if book_id is None:
        return BOOKS[0]

    for book in BOOKS:
        if book.get("book_id") == book_id or str(book.get("book_id")) == str(book_id):
            return book
        if book.get("id") == book_id:
            return book
    return BOOKS[0]

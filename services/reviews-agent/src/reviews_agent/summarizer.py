def summarize(reviews: list[str]) -> str:
    if not reviews:
        return "No reviews supplied."
    return f"{len(reviews)} review(s) received for summarization."

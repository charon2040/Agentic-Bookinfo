def summarize(reviews: list[str]) -> str:
    if not reviews:
        return "No reviews supplied."
    sample = " ".join(reviews[:2])
    return f"{len(reviews)} review(s) analyzed. {sample}"[:240]

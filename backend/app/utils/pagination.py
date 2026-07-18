import math


def calculate_total_pages(total_items: int, page_size: int) -> int:
    """Always returns at least 1, so an empty result set reports a single
    (empty) page instead of a nonsensical 0.
    """
    if page_size <= 0:
        return 1
    return max(1, math.ceil(total_items / page_size))

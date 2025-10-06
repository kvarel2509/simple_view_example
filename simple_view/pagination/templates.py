class LimitOffsetSliceMixin:
    """Миксин с логикой определения среза для limit-offset пагинации"""

    def create_slice(self, limit: int, offset: int) -> slice:
        return slice(offset, limit + offset)


class PageSliceMixin:
    """Миксин с логикой определения среза для page пагинации"""

    def create_slice(self, page: int, page_size: int) -> slice:
        start = (page - 1) * page_size
        stop = start + page_size
        return slice(start, stop)

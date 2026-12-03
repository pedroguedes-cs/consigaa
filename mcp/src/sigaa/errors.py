"""What can go wrong while reading SIGAA, in words the Student can act on."""


class SigaaError(Exception):
    """SIGAA could not be read."""


class SignInError(SigaaError):
    """SIGAA did not accept the Student's username and password."""


class PageChangedError(SigaaError):
    """SIGAA answered with a page that does not look like the recorded one."""

    def __init__(self, page: str, detail: str):
        super().__init__(f"UFRN's SIGAA changed {page} ({detail}); consigaa needs an update to read it")

"""What can go wrong while reading SIGAA, in words the Student can act on."""

from manifest import NAME


class SigaaError(Exception):
    """SIGAA could not be read."""


class SignInError(SigaaError):
    """SIGAA did not complete the Student's sign-in."""


class PageChangedError(SigaaError):
    """SIGAA answered with a page that does not look like the recorded one, even when asked again."""

    def __init__(self, page: str, detail: str):
        super().__init__(
            f"UFRN's SIGAA showed {page} in a way {NAME} does not recognize ({detail}); SIGAA may be having "
            f"trouble, so try again in a few minutes; if it keeps happening, {NAME} needs an update to read it"
        )


class NoClassesFoundError(SigaaError):
    """No Class could be read: the semester may have none, or SIGAA changed the pages that list them."""

    def __init__(self):
        super().__init__(
            f"{NAME} found no Classes of the Student this semester in UFRN's SIGAA; "
            f"if the Student has Classes, {NAME} needs an update to read them"
        )

"""What can go wrong while reading SIGAA, in words the Student can act on."""


class SigaaError(Exception):
    """SIGAA could not be read."""


class SignInError(SigaaError):
    """SIGAA did not accept the Student's username and password."""


class PageChangedError(SigaaError):
    """SIGAA answered with a page that does not look like the recorded one."""

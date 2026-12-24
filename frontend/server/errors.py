"""The one error type that reaches the page."""


class Refused(Exception):
    """A request that cannot be carried out.

    `code` is a key of the interface text (`error.<code>` in web/strings.js).
    `detail` is raw output of a tool, shown as it is.
    """

    def __init__(self, code, detail="", status=400, **params):
        super().__init__(code)
        self.code = code
        self.detail = detail
        self.status = status
        self.params = params

    def as_json(self):
        return {"error": self.code, "detail": self.detail, "params": self.params}

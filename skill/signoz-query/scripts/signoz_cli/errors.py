"""统一可识别错误与退出码。"""

EXIT_CODES = {
    "INVALID_ARGUMENT": 2,
    "CONFIG_REQUIRED": 3, "ENVIRONMENT_REQUIRED": 3, "CONFIG_INVALID": 3,
    "AUTHENTICATION_FAILED": 4, "PERMISSION_DENIED": 4,
    "DEPENDENCY_MISSING": 5, "RUNTIME_UNSUPPORTED": 5,
    "NETWORK_ERROR": 6, "UPSTREAM_ERROR": 6, "UNSUPPORTED_FEATURE": 6,
    "DOC_NOT_FOUND": 7, "HEADING_NOT_FOUND": 7,
}


class CliError(Exception):
    """携带稳定错误码、简洁提示和结构化补充信息。"""

    def __init__(self, code, message, **details):
        super().__init__(message)
        self.code = code
        self.details = details
        self.exit_code = EXIT_CODES.get(code, 1)

    def payload(self):
        return {"error": {"code": self.code, "message": str(self), "details": self.details}}

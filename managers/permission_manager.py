class PermissionManager:

    def __init__(self):
        self.allowed = []

    def allow(self, tool):
        self.allowed.append(tool)

    def check(self, tool):
        return tool in self.allowed
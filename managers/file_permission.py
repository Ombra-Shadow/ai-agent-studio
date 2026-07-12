class FilePermission:

    def __init__(self):
        self.rules = {}

    def allow(self, file):
        self.rules[file] = True

    def can_edit(self, file):
        return self.rules.get(file, False)
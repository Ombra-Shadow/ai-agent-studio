class Plugin:

    def __init__(self, name, tool):
        self.name = name
        self.tool = tool


class Marketplace:

    def __init__(self):
        self.plugins = []

    def install(self, plugin):
        self.plugins.append(plugin)
class Project:

    def __init__(self, name):
        self.name = name
        self.files = []
        self.history = []

    def add_file(self, file):
        self.files.append(file)
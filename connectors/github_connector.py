from github import Github


class GitHubConnector:

    name="github"

    def __init__(self, token):
        self.github = Github(token)

    def repositories(self):
        user = self.github.get_user()
        return [repo.name for repo in user.get_repos()]

    def create_file(self, repo_name, path, content):
        repo = self.github.get_repo(repo_name)
        repo.create_file(path, "AI Agent update", content)
        return "File created"
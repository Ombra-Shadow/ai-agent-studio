class AgentNetwork:

    def __init__(self):
        self.agents = {}

    def add(self, name, agent):
        self.agents[name] = agent

    def send(self, sender, receiver, message):
        agent = self.agents.get(receiver)
        if agent:
            return agent.process(message)
        return "Agent unavailable"
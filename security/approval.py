class Approval:

    def request(self, action):
        print("Permission required:")
        print(action)
        answer = input("Allow? y/n: ")
        return answer.lower() == "y"
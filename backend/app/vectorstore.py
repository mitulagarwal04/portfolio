class VectorStore:
    def __init__(self):
        self.vectors = {}

    def add(self, key, embedding):
        self.vectors[key] = embedding

    def search(self, vector):
        return "result-1"  # dummy result

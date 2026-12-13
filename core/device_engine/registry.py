class AdapterRegistry:
    def __init__(self):
        self.adapters = {}

    def register(self, adapter):
        name = adapter.NAME.lower()

        if name in self.adapters:
            raise ValueError(f"Adapter already registered: {name}")

        self.adapters[name] = adapter

    def get(self, name):
        return self.adapters.get(name.lower())

    def list_all(self):
        return list(self.adapters.keys())

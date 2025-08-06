# Registry for dynamic nodes
class NodeRegistry:
    def __init__(self):
        self.db_nodes = {}  # {name: handler}
        self.doc_nodes = {}  # {name: handler}
        self.personas = {}  # {name: config}

    def add_db_node(self, name, handler):
        self.db_nodes[name] = handler

    def add_doc_node(self, name, handler):
        self.doc_nodes[name] = handler

    def add_persona(self, name, config):
        self.personas[name] = config

    def get_db_node(self, name):
        return self.db_nodes.get(name)

    def get_doc_node(self, name):
        return self.doc_nodes.get(name)

    def get_persona(self, name):
        return self.personas.get(name)

# Singleton instance
node_registry = NodeRegistry()

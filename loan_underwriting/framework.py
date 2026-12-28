try:
    from semantic_kernel import Kernel
    from semantic_kernel.functions import kernel_function
    SK_AVAILABLE = True
except ImportError:
    Kernel = None
    SK_AVAILABLE = False
    def kernel_function(*args, **kwargs):
        def decorate(fn): return fn
        return decorate

class AgentFramework:
    """Registers specialized workers as Semantic Kernel plugins."""
    def __init__(self):
        if not SK_AVAILABLE:
            raise RuntimeError("Install Semantic Kernel using: pip install -r requirements.txt")
        self.kernel = Kernel()
        self.registered_agents = []
    def register(self, name, worker):
        self.kernel.add_plugin(plugin=worker, plugin_name=name)
        self.registered_agents.append(name)

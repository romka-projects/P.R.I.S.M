class MouseWheelScroller:
    """Compatibility helper for mouse-wheel scrolling."""

    def __init__(self, target=None, units=3):
        self.target = target
        self.units = units

    def bind_recursive(self, widget):
        pass

    def bind(self, widget):
        pass

    def on_mousewheel(self, event):
        pass

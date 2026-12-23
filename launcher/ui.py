import os
os.environ.setdefault("WINIT_UNIX_BACKEND", "x11")

import slint

ui = slint.load_file("./launcher/ui.slint")
window = ui.MainWindow()
window.run()
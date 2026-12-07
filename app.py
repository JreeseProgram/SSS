import sys
from PySide6.QtCore import QEvent, QObject, QTimer, QUrl, Qt
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QFileDialog, QMessageBox, QPushButton, QStackedWidget, QToolTip, QVBoxLayout, QWidget
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from page_layouts import SnipScreen, SimpleSizeScreen, SaveScreen, LoginScreen, SignUpScreen, SelectFile, AdvancedSizeScreen
from PySide6.QtGui import QCursor

# Fixes Tooltip times being so long
class fastTooltips(QObject):

    def __init__(self, delay_ms=150, parent=None):
        super().__init__(parent)
        self.delay_ms = delay_ms
        self.target_widget = None

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.showTooltip)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Enter and obj.toolTip():
            self.target_widget = obj
            self.timer.start(self.delay_ms)
            return False    
        elif event.type() == QEvent.Type.ToolTip:
            return True
        elif event.type() == QEvent.Type.Leave:
            self.timer.stop()
            self.target_widget = None
            QToolTip.hideText()
            return False
        return super.eventFilter(obj, event)

    def showTooltip(self):
        if self.target_widget and self.target_widget.underMouse():
            QToolTip.showText(QCursor.pos(), self.target_widget.toolTip(), self.target_widget)
    
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SSS")
        self.resize(800, 550)
        self.media_path = None

        self.using_advanced = False
        

        self.snip_screen = SnipScreen(self)
        self.login_screen = LoginScreen(self)
        self.signup_screen = SignUpScreen(self)
        self.simple_size_screen = SimpleSizeScreen(self)
        self.advanced_size_screen = AdvancedSizeScreen(self)
        self.saves_screen = SaveScreen(self)
        self.file_select = SelectFile(self)

        self.master_stack = QStackedWidget()
        self.login_stack = QStackedWidget()
        self.main_workflow_stack = QStackedWidget()
        self.main_workflow = QWidget()
        
        main_workflow_layout = QVBoxLayout(self.main_workflow)
        main_workflow_layout.addWidget(self.main_workflow_stack, stretch=9)

        
        main_workflow_shelf = QHBoxLayout()
        self.button_snip = QPushButton("Snip")
        self.button_snip.setCheckable(True)
        self.button_size = QPushButton("Size")
        self.button_size.setCheckable(True)
        self.button_save = QPushButton("Save")
        self.button_save.setCheckable(True)



        main_workflow_shelf.addWidget(self.button_snip)
        main_workflow_shelf.addWidget(self.button_size)
        main_workflow_shelf.addWidget(self.button_save)

        main_workflow_layout.addLayout(main_workflow_shelf, stretch=1)

        self.login_stack.addWidget(self.login_screen) # [0]
        self.login_stack.addWidget(self.signup_screen) # [1]
        self.login_stack.addWidget(self.file_select) # [2]

        self.main_workflow_stack.addWidget(self.snip_screen)
        self.main_workflow_stack.addWidget(self.simple_size_screen)
        self.main_workflow_stack.addWidget(self.saves_screen)
        self.main_workflow_stack.addWidget(self.advanced_size_screen)

        self.button_snip.clicked.connect(lambda: self.main_workflow_stack.setCurrentIndex(0))
        self.button_size.clicked.connect(lambda: self.main_workflow_stack.setCurrentIndex(self.determine_size_screen()))
        self.button_save.clicked.connect(lambda: self.main_workflow_stack.setCurrentIndex(2))

        self.snip_screen.player.playbackStateChanged.connect(self.snip_screen.playback_state_change)
        

        self.master_stack.addWidget(self.login_stack) # [0]
        self.master_stack.addWidget(self.main_workflow) # [1]
        self.setCentralWidget(self.master_stack)

        self.login_stack.setCurrentIndex(0)
        self.main_workflow_stack.setCurrentIndex(0)

    #Connections
        self.bind_navigation_routes()
        self.activate_visual_selection_SSS()
        self.button_snip.setChecked(True) # initial page
        self.create_menu()

    def bind_navigation_routes(self):
        self.signup_screen.sign_up_button.clicked.connect(lambda: self.login_stack.setCurrentIndex(2))
        self.signup_screen.return_sign_in_button.clicked.connect(lambda: self.login_stack.setCurrentIndex(0))
        
        
        self.snip_screen.player.durationChanged.connect(self.snip_screen.handle_duration_change)
        self.snip_screen.player.positionChanged.connect(self.snip_screen.handle_position_change)

        self.login_screen.sign_in_button.clicked.connect(lambda: self.login_stack.setCurrentIndex(2)) #File Pick
        self.login_screen.sign_up_button.clicked.connect(lambda: self.login_stack.setCurrentIndex(1)) #Sign up

        self.button_size.clicked.connect(lambda: self.snip_screen.player.pause())
        self.button_size.clicked.connect(lambda: self.snip_screen.play_button.setChecked(False))
        self.button_save.clicked.connect(lambda: self.snip_screen.player.pause())
        self.button_save.clicked.connect(lambda: self.snip_screen.play_button.setChecked(False))

    def toggle_advanced(self): self.using_advanced = not self.using_advanced

    def activate_visual_selection_SSS(self):
        self.button_snip.clicked.connect(lambda: self.button_snip.setChecked(True))
        self.button_snip.clicked.connect(lambda: self.button_size.setChecked(False))
        self.button_snip.clicked.connect(lambda: self.button_save.setChecked(False))

        self.button_size.clicked.connect(lambda: self.button_size.setChecked(True))
        self.button_size.clicked.connect(lambda: self.button_snip.setChecked(False))
        self.button_size.clicked.connect(lambda: self.button_save.setChecked(False))

        self.button_save.clicked.connect(lambda: self.button_save.setChecked(True))
        self.button_save.clicked.connect(lambda: self.button_snip.setChecked(False))
        self.button_save.clicked.connect(lambda: self.button_size.setChecked(False))
        

    def determine_size_screen(self):
        if self.using_advanced:
            return 3
        else:
            return 1

    def create_menu(self):
        """Generates native system menu navigation entries"""
        menu_bar = self.menuBar()
        settings_menu = menu_bar.addMenu("&Settings")
        
        sign_out = settings_menu.addAction("&Sign Out")
        sign_out.triggered.connect(lambda: self.master_stack.setCurrentIndex(0))
        sign_out.triggered.connect(lambda: self.login_stack.setCurrentIndex(0))
        sign_out.triggered.connect(lambda: self.main_workflow_stack.setCurrentIndex(0))
        sign_out.triggered.connect(lambda: self.snip_screen.play_button.setChecked(False))
        sign_out.triggered.connect(lambda: self.snip_screen.player.pause())
        
        
        new_project = settings_menu.addAction("&New Project")

        new_project.triggered.connect(lambda: self.configure_new_project())
        sign_out.triggered.connect(lambda: self.main_workflow_stack.setCurrentIndex(0))
        

    def configure_new_project(self):
        confirm_new_project = QMessageBox(self)
        confirm_new_project.setText("Are You Sure You Want To Start A New Project?\nAll Edits Will Be Lost...")
        confirm_new_project.setWindowTitle("Confirm New Project")
        new_project=confirm_new_project.addButton("Start New Project", QMessageBox.AcceptRole)
        remain=confirm_new_project.addButton("Remain in project", QMessageBox.RejectRole)
        confirm_new_project.setDefaultButton(remain)

        confirm_new_project.exec()

        if(confirm_new_project.clickedButton() == new_project):

            self.master_stack.setCurrentIndex(0)
            self.login_stack.setCurrentIndex(3)
            self.snip_screen.play_button.setChecked(False)
            self.snip_screen.player.pause()

            self.simple_size_screen.predicted_size_label.setText("Predicted Size: 0.00 MB")
            self.simple_size_screen.predicted_resolution.setText("Resolution: 1920x1080")
            self.simple_size_screen.predicted_fps.setText("Frame Rate: 30FPS")
            self.simple_size_screen.predicted_codec.setText("Codec: H.265")
            self.simple_size_screen.predicted_bitrate.setText("Bitrate: 5 Kbps")

            self.simple_size_screen.size_increment_num.setText("5")
            self.simple_size_screen.size_increment_dropdown.setCurrentIndex(0)
            self.simple_size_screen.size_increment_slider.setValue(5)

            self.simple_size_screen.size_select_num.setText("5")
            self.simple_size_screen.size_select_dropdown.setCurrentIndex(0)

            self.advanced_size_screen.predicted_size_label.setText("Predicted Size: 0.00 MB")
            self.advanced_size_screen.predicted_resolution.setText("Resolution: 1920x1080")
            self.advanced_size_screen.predicted_fps.setText("Frame Rate: 30FPS")
            self.advanced_size_screen.predicted_fps.setText("Codec: H.265")
            self.advanced_size_screen.predicted_bitrate.setText("Bitrate: 5 Kbps")

            self.advanced_size_screen.framerate_input.setText("30")
            self.advanced_size_screen.width_input.setText("1920")
            self.advanced_size_screen.height_input.setText("1080")
            self.advanced_size_screen.codec_dropdown.setCurrentIndex(1)
            self.advanced_size_screen.bitrate_input.setText("15")
            self.advanced_size_screen.bitrate_dropdown.setCurrentIndex(1)

            if self.snip_screen.snip_button.isChecked():
                self.snip_screen.handle_snip_toggle()
                self.snip_screen.snip_button.setChecked(False)
            self.snip_screen.repeat_button.setChecked(False)

            self.saves_screen.file_name.setText("")
        


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
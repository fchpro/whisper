"""Main window for Whisper GUI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from loguru import logger
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSizePolicy,
    QStackedWidget,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import whisper

from ..core.settings import get_settings
from ..core.utils import get_available_devices, get_input_devices
from ..services.hotkeys import GlobalHotkeyManager
from ..services.sounds import (
    play_start_recording,
    play_stop_recording,
    play_transcription_complete,
)
from ..styles import get_theme, PALETTES
from ..workers import LiveTranscriptionThread, ModelLoaderThread, TranscriptionThread

# Model info with approximate sizes
MODEL_INFO: dict[str, str] = {
    "tiny": "~39M parameters, fastest",
    "tiny.en": "~39M parameters, English-only",
    "base": "~74M parameters, fast",
    "base.en": "~74M parameters, English-only",
    "small": "~244M parameters, balanced",
    "small.en": "~244M parameters, English-only",
    "medium": "~769M parameters, accurate",
    "medium.en": "~769M parameters, English-only",
    "large-v1": "~1550M parameters",
    "large-v2": "~1550M parameters, improved",
    "large-v3": "~1550M parameters, latest",
    "large": "~1550M parameters (alias for large-v3)",
    "large-v3-turbo": "~809M parameters, fast + accurate",
    "turbo": "~809M parameters (alias for large-v3-turbo)",
}

# Languages supported by Whisper
LANGUAGES: dict[str, str | None] = {
    "Auto-detect": None,
    "English": "en",
    "Chinese": "zh",
    "German": "de",
    "Spanish": "es",
    "Russian": "ru",
    "Korean": "ko",
    "French": "fr",
    "Japanese": "ja",
    "Portuguese": "pt",
    "Turkish": "tr",
    "Polish": "pl",
    "Catalan": "ca",
    "Dutch": "nl",
    "Arabic": "ar",
    "Swedish": "sv",
    "Italian": "it",
    "Indonesian": "id",
    "Hindi": "hi",
    "Finnish": "fi",
    "Vietnamese": "vi",
    "Hebrew": "he",
    "Ukrainian": "uk",
    "Greek": "el",
    "Malay": "ms",
    "Czech": "cs",
    "Romanian": "ro",
    "Danish": "da",
    "Hungarian": "hu",
    "Tamil": "ta",
    "Norwegian": "no",
    "Thai": "th",
    "Urdu": "ur",
    "Croatian": "hr",
    "Bulgarian": "bg",
    "Lithuanian": "lt",
    "Latin": "la",
    "Maori": "mi",
    "Malayalam": "ml",
    "Welsh": "cy",
    "Slovak": "sk",
    "Telugu": "te",
    "Persian": "fa",
    "Latvian": "lv",
    "Bengali": "bn",
    "Serbian": "sr",
    "Azerbaijani": "az",
    "Slovenian": "sl",
    "Kannada": "kn",
    "Estonian": "et",
    "Macedonian": "mk",
    "Breton": "br",
    "Basque": "eu",
    "Icelandic": "is",
    "Armenian": "hy",
    "Nepali": "ne",
    "Mongolian": "mn",
    "Bosnian": "bs",
    "Kazakh": "kk",
    "Albanian": "sq",
    "Swahili": "sw",
    "Galician": "gl",
    "Marathi": "mr",
    "Punjabi": "pa",
    "Sinhala": "si",
    "Khmer": "km",
    "Shona": "sn",
    "Yoruba": "yo",
    "Somali": "so",
    "Afrikaans": "af",
    "Occitan": "oc",
    "Georgian": "ka",
    "Belarusian": "be",
    "Tajik": "tg",
    "Sindhi": "sd",
    "Gujarati": "gu",
    "Amharic": "am",
    "Yiddish": "yi",
    "Lao": "lo",
    "Uzbek": "uz",
    "Faroese": "fo",
    "Haitian Creole": "ht",
    "Pashto": "ps",
    "Turkmen": "tk",
    "Nynorsk": "nn",
    "Maltese": "mt",
    "Sanskrit": "sa",
    "Luxembourgish": "lb",
    "Myanmar": "my",
    "Tibetan": "bo",
    "Tagalog": "tl",
}


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self) -> None:
        super().__init__()
        self.settings = get_settings()
        self.transcription_thread: TranscriptionThread | None = None
        self.live_thread: LiveTranscriptionThread | None = None
        self._cached_model: Any = None
        self._cached_model_name: str | None = None
        self._cached_model_device: str | None = None
        self._model_loader_thread: ModelLoaderThread | None = None
        self._force_quit = False
        
        self._setup_ui()
        self._setup_system_tray()
        self._setup_hotkeys()
        self._load_settings()
        self._preload_current_model()
        logger.info("Whisper GUI initialized")

    def _setup_hotkeys(self) -> None:
        """Set up global hotkeys."""
        hotkey = self.settings.get_hotkey()
        self.hotkey_manager = GlobalHotkeyManager(self, hotkey=hotkey)
        self.hotkey_manager.toggle_recording.connect(self._on_hotkey_toggle_recording)
        self.hotkey_manager.start()

    def _setup_system_tray(self) -> None:
        """Set up system tray icon and menu."""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Use application icon or create a simple one
        icon = self.style().standardIcon(self.style().StandardPixmap.SP_MediaVolume)
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip("Whisper - Speech to Text")
        
        # Create tray menu
        tray_menu = QMenu()
        
        # Show/Hide action
        self.show_action = QAction("Show Window", self)
        self.show_action.triggered.connect(self._show_from_tray)
        tray_menu.addAction(self.show_action)
        
        # Recording toggle action
        hotkey = self.settings.get_hotkey()
        self.record_action = QAction(f"Toggle Recording ({hotkey})", self)
        self.record_action.triggered.connect(self._on_hotkey_toggle_recording)
        tray_menu.addAction(self.record_action)
        
        tray_menu.addSeparator()
        
        # Quit action
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self._quit_from_tray)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        
        # Double-click to show window
        self.tray_icon.activated.connect(self._on_tray_activated)
        
        # Show tray icon
        self.tray_icon.show()
        logger.info("System tray icon initialized")

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """Handle tray icon activation."""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_from_tray()

    def _show_from_tray(self) -> None:
        """Show and restore window from tray."""
        self.show()
        self.setWindowState(self.windowState() & ~Qt.WindowMinimized | Qt.WindowActive)
        self.activateWindow()
        self.raise_()

    def _quit_from_tray(self) -> None:
        """Quit application from tray menu."""
        self._force_quit = True
        self.close()

    def _on_hotkey_toggle_recording(self) -> None:
        """Handle global hotkey to toggle recording."""
        # Switch to microphone mode if not already
        if not self.mic_radio.isChecked():
            self.mic_radio.setChecked(True)
        
        # Toggle recording
        self._toggle_recording()
        
        # Show notification if minimized
        if not self.isVisible() or self.isMinimized():
            if self.live_thread and self.live_thread.isRunning():
                self.tray_icon.showMessage(
                    "Whisper",
                    "Recording started...",
                    QSystemTrayIcon.MessageIcon.Information,
                    1000
                )

    def _load_settings(self) -> None:
        """Load saved settings into UI."""
        # Model
        saved_model = self.settings.get_model()
        idx = self.model_combo.findData(saved_model)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        
        # Language
        saved_lang = self.settings.get_language()
        idx = self.language_combo.findData(saved_lang)
        if idx >= 0:
            self.language_combo.setCurrentIndex(idx)
        
        # Task
        saved_task = self.settings.get_task()
        idx = self.task_combo.findData(saved_task)
        if idx >= 0:
            self.task_combo.setCurrentIndex(idx)
        
        # Device
        saved_device = self.settings.get_device()
        if saved_device:
            idx = self.device_combo.findData(saved_device)
            if idx >= 0:
                self.device_combo.setCurrentIndex(idx)
        
        # Input device
        saved_input = self.settings.get_input_device()
        if saved_input is not None:
            idx = self.input_device_combo.findData(saved_input)
            if idx >= 0:
                self.input_device_combo.setCurrentIndex(idx)
        
        # Output options
        self.lowercase_checkbox.setChecked(self.settings.get_lowercase())
        self.no_period_checkbox.setChecked(self.settings.get_no_period())
        
        # Tray options
        self.minimize_to_tray_checkbox.setChecked(self.settings.get_minimize_to_tray())
        
        # Theme
        saved_theme = self.settings.get_theme()
        idx = self.theme_combo.findData(saved_theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)
        
        # Window geometry
        geometry = self.settings.get_window_geometry()
        if geometry:
            self.restoreGeometry(geometry)
        
        logger.info("Settings loaded")

    def _save_settings(self) -> None:
        """Save current UI state to settings."""
        self.settings.set_model(self.model_combo.currentData())
        self.settings.set_language(self.language_combo.currentData())
        self.settings.set_task(self.task_combo.currentData())
        self.settings.set_device(self.device_combo.currentData())
        self.settings.set_input_device(self.input_device_combo.currentData())
        self.settings.set_lowercase(self.lowercase_checkbox.isChecked())
        self.settings.set_no_period(self.no_period_checkbox.isChecked())
        self.settings.set_minimize_to_tray(self.minimize_to_tray_checkbox.isChecked())
        self.settings.set_theme(self.theme_combo.currentData())
        self.settings.save_window_geometry(self.saveGeometry())
        self.settings.sync()
        logger.debug("Settings saved")

    def _on_theme_changed(self) -> None:
        """Handle theme selection change."""
        theme_name = self.theme_combo.currentData()
        if theme_name and theme_name in PALETTES:
            from ..styles import Theme, set_theme
            theme = Theme(palette=PALETTES[theme_name])
            set_theme(theme)
            theme.apply_to_app(QApplication.instance())
            self._save_settings()

    def _setup_ui(self) -> None:
        """Set up the user interface."""
        self.setWindowTitle("Whisper - Speech to Text")
        self.setMinimumSize(800, 750)

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        # Settings group
        settings_group = QGroupBox("Settings")
        settings_layout = QVBoxLayout(settings_group)

        # Model selection row
        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        for model in whisper.available_models():
            info = MODEL_INFO.get(model, "")
            self.model_combo.addItem(f"{model} - {info}" if info else model, model)
        self.model_combo.setCurrentIndex(
            self.model_combo.findData("turbo")
        )
        self.model_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        model_row.addWidget(self.model_combo)
        settings_layout.addLayout(model_row)

        # Language and task row
        lang_task_row = QHBoxLayout()

        lang_task_row.addWidget(QLabel("Language:"))
        self.language_combo = QComboBox()
        for name, code in LANGUAGES.items():
            self.language_combo.addItem(name, code)
        self.language_combo.setCurrentIndex(
            self.language_combo.findData("en")
        )
        self.language_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        lang_task_row.addWidget(self.language_combo)

        lang_task_row.addSpacing(20)

        lang_task_row.addWidget(QLabel("Task:"))
        self.task_combo = QComboBox()
        self.task_combo.addItem("Transcribe (same language)", "transcribe")
        self.task_combo.addItem("Translate to English", "translate")
        self.task_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        lang_task_row.addWidget(self.task_combo)

        settings_layout.addLayout(lang_task_row)

        # Device and Theme row
        device_theme_row = QHBoxLayout()
        
        device_theme_row.addWidget(QLabel("Device:"))
        self.device_combo = QComboBox()
        devices = get_available_devices()
        for display_name, device_id in devices:
            self.device_combo.addItem(display_name, device_id)
        self.device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        device_theme_row.addWidget(self.device_combo)
        
        device_theme_row.addSpacing(20)
        
        device_theme_row.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        for name in PALETTES.keys():
            self.theme_combo.addItem(name.capitalize(), name)
        self.theme_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        device_theme_row.addWidget(self.theme_combo)
        
        settings_layout.addLayout(device_theme_row)

        # Output options row
        options_row = QHBoxLayout()
        self.lowercase_checkbox = QCheckBox("Lowercase output")
        options_row.addWidget(self.lowercase_checkbox)
        self.no_period_checkbox = QCheckBox("Remove trailing period")
        options_row.addWidget(self.no_period_checkbox)
        options_row.addStretch()
        
        # Tray option
        self.minimize_to_tray_checkbox = QCheckBox("Minimize to tray")
        self.minimize_to_tray_checkbox.setChecked(True)
        options_row.addWidget(self.minimize_to_tray_checkbox)
        
        settings_layout.addLayout(options_row)

        # Connect model/device changes to preload and save
        self.model_combo.currentIndexChanged.connect(self._preload_current_model)
        self.model_combo.currentIndexChanged.connect(self._save_settings)
        self.device_combo.currentIndexChanged.connect(self._preload_current_model)
        self.device_combo.currentIndexChanged.connect(self._save_settings)
        self.language_combo.currentIndexChanged.connect(self._save_settings)
        self.task_combo.currentIndexChanged.connect(self._save_settings)
        self.lowercase_checkbox.toggled.connect(self._save_settings)
        self.no_period_checkbox.toggled.connect(self._save_settings)
        self.minimize_to_tray_checkbox.toggled.connect(self._save_settings)

        layout.addWidget(settings_group)

        # Audio Source group
        source_group = QGroupBox("Audio Source")
        source_layout = QVBoxLayout(source_group)

        # Radio buttons for source selection
        source_radio_row = QHBoxLayout()
        self.source_button_group = QButtonGroup(self)
        
        self.file_radio = QRadioButton("Audio File")
        self.file_radio.setChecked(True)
        self.source_button_group.addButton(self.file_radio, 0)
        source_radio_row.addWidget(self.file_radio)

        self.mic_radio = QRadioButton("Microphone")
        self.source_button_group.addButton(self.mic_radio, 1)
        source_radio_row.addWidget(self.mic_radio)

        source_radio_row.addStretch()
        source_layout.addLayout(source_radio_row)

        # Stacked widget for file/microphone panels
        self.source_stack = QStackedWidget()

        # File panel
        file_panel = QWidget()
        file_panel_layout = QHBoxLayout(file_panel)
        file_panel_layout.setContentsMargins(0, 8, 0, 0)
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Select an audio file...")
        self.file_path_edit.setReadOnly(True)
        file_panel_layout.addWidget(self.file_path_edit)

        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_file)
        file_panel_layout.addWidget(browse_btn)
        self.source_stack.addWidget(file_panel)

        # Microphone panel
        mic_panel = QWidget()
        mic_panel_layout = QVBoxLayout(mic_panel)
        mic_panel_layout.setContentsMargins(0, 8, 0, 0)

        # Input device selection
        input_device_row = QHBoxLayout()
        input_device_row.addWidget(QLabel("Input Device:"))
        self.input_device_combo = QComboBox()
        for name, device_id in get_input_devices():
            self.input_device_combo.addItem(name, device_id)
        self.input_device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.input_device_combo.currentIndexChanged.connect(self._save_settings)
        input_device_row.addWidget(self.input_device_combo)
        mic_panel_layout.addLayout(input_device_row)

        # Audio level indicator
        level_row = QHBoxLayout()
        level_row.addWidget(QLabel("Level:"))
        self.level_bar = QProgressBar()
        self.level_bar.setMaximum(100)
        self.level_bar.setValue(0)
        self.level_bar.setTextVisible(False)
        self.level_bar.setMaximumHeight(20)
        self.level_bar.setProperty("level", True)  # For styling
        level_row.addWidget(self.level_bar)
        mic_panel_layout.addLayout(level_row)

        # Recording controls
        mic_btn_row = QHBoxLayout()
        self.record_btn = QPushButton("🎤 Start Recording")
        self.record_btn.setMinimumHeight(36)
        self.record_btn.clicked.connect(self._toggle_recording)
        mic_btn_row.addWidget(self.record_btn)

        self.recording_status = QLabel("Ready to record")
        self.recording_status.setAlignment(Qt.AlignCenter)
        mic_btn_row.addWidget(self.recording_status)
        mic_btn_row.addStretch()
        mic_panel_layout.addLayout(mic_btn_row)

        self.source_stack.addWidget(mic_panel)

        source_layout.addWidget(self.source_stack)
        layout.addWidget(source_group)

        # Connect radio buttons to stack
        self.file_radio.toggled.connect(self._on_source_changed)

        # Action buttons (for file mode)
        self.file_action_widget = QWidget()
        btn_row = QHBoxLayout(self.file_action_widget)
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.addStretch()

        self.transcribe_btn = QPushButton("Transcribe")
        self.transcribe_btn.setMinimumWidth(120)
        self.transcribe_btn.setMinimumHeight(36)
        font = self.transcribe_btn.font()
        font.setPointSize(11)
        font.setBold(True)
        self.transcribe_btn.setFont(font)
        self.transcribe_btn.clicked.connect(self._start_transcription)
        btn_row.addWidget(self.transcribe_btn)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setMinimumWidth(100)
        self.cancel_btn.setMinimumHeight(36)
        self.cancel_btn.clicked.connect(self._cancel_transcription)
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.setProperty("secondary", True)  # For styling
        btn_row.addWidget(self.cancel_btn)

        btn_row.addStretch()
        layout.addWidget(self.file_action_widget)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Ready")
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        # Output group
        output_group = QGroupBox("Transcription Output")
        output_layout = QVBoxLayout(output_group)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setPlaceholderText(
            "Transcription will appear here after processing..."
        )
        output_layout.addWidget(self.output_text)

        # Copy and save buttons
        output_btn_row = QHBoxLayout()
        output_btn_row.addStretch()

        copy_btn = QPushButton("Copy to Clipboard")
        copy_btn.clicked.connect(self._copy_output)
        output_btn_row.addWidget(copy_btn)

        save_btn = QPushButton("Save to File")
        save_btn.clicked.connect(self._save_output)
        save_btn.setProperty("secondary", True)
        output_btn_row.addWidget(save_btn)

        output_layout.addLayout(output_btn_row)

        layout.addWidget(output_group, stretch=1)

    def _on_source_changed(self, checked: bool) -> None:
        """Handle audio source radio button change."""
        if self.file_radio.isChecked():
            self.source_stack.setCurrentIndex(0)
            self.file_action_widget.setVisible(True)
        else:
            self.source_stack.setCurrentIndex(1)
            self.file_action_widget.setVisible(False)

    def _browse_file(self) -> None:
        """Open file dialog to select audio file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Audio File",
            "",
            "Audio Files (*.mp3 *.wav *.flac *.m4a *.ogg *.wma *.aac *.opus);;All Files (*)",
        )
        if file_path:
            self.file_path_edit.setText(file_path)
            logger.info(f"Selected file: {file_path}")

    def _start_transcription(self) -> None:
        """Start the transcription process for file."""
        audio_path = self.file_path_edit.text()
        if not audio_path:
            QMessageBox.warning(self, "No File", "Please select an audio file first.")
            return

        if not Path(audio_path).exists():
            QMessageBox.warning(self, "File Not Found", "The selected file does not exist.")
            return

        model_name = self.model_combo.currentData()
        language = self.language_combo.currentData()
        task = self.task_combo.currentData()
        device = self.device_combo.currentData()

        logger.info(
            f"Starting transcription: model={model_name}, lang={language}, task={task}, device={device}"
        )

        # Update UI state
        self.transcribe_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setMaximum(0)  # Indeterminate
        self.output_text.clear()

        # Start worker thread (use cached model if available)
        cached_model = self.get_cached_model()
        self.transcription_thread = TranscriptionThread(
            audio_path, model_name, language, task, device, cached_model, parent=self
        )
        self.transcription_thread.progress.connect(self._on_progress)
        self.transcription_thread.finished_signal.connect(self._on_finished)
        self.transcription_thread.error.connect(self._on_error)
        self.transcription_thread.finished.connect(self._on_thread_done)
        self.transcription_thread.start()

    def _cancel_transcription(self) -> None:
        """Cancel the ongoing transcription."""
        if self.transcription_thread:
            self.transcription_thread.cancel()
            self.status_label.setText("Cancelling...")
            logger.info("Transcription cancelled by user")

    def _toggle_recording(self) -> None:
        """Toggle microphone recording on/off."""
        if self.live_thread and self.live_thread.isRunning():
            self._stop_recording()
        else:
            self._start_recording()

    def _start_recording(self) -> None:
        """Start microphone recording."""
        model_name = self.model_combo.currentData()
        language = self.language_combo.currentData()
        task = self.task_combo.currentData()
        device = self.device_combo.currentData()
        input_device = self.input_device_combo.currentData()
        cached_model = self.get_cached_model()

        logger.info(f"Starting live recording: model={model_name}, device={device}, input={input_device}")

        # Disable button while preparing
        if cached_model:
            self.record_btn.setText("Starting...")
        else:
            self.record_btn.setText("Loading model...")
        self.record_btn.setEnabled(False)
        self.recording_status.setText("Preparing..." if cached_model else "Loading model, please wait...")
        self.output_text.clear()
        self.progress_bar.setMaximum(0)  # Indeterminate

        self.live_thread = LiveTranscriptionThread(
            model_name, language, task, device, input_device, cached_model, parent=self
        )
        self.live_thread.progress.connect(self._on_progress)
        self.live_thread.recording_started.connect(self._on_recording_started)
        self.live_thread.level.connect(self._on_audio_level)
        self.live_thread.final_transcription.connect(self._on_finished)
        self.live_thread.error.connect(self._on_live_error)
        self.live_thread.finished.connect(self._on_live_done)
        self.live_thread.start()

    def _on_recording_started(self) -> None:
        """Handle recording started signal."""
        self.record_btn.setText("⏹ Stop Recording")
        self.record_btn.setProperty("recording", True)
        self.record_btn.style().unpolish(self.record_btn)
        self.record_btn.style().polish(self.record_btn)
        self.record_btn.setEnabled(True)
        self.recording_status.setText("Recording... Click Stop when done.")
        play_start_recording()

    def _stop_recording(self) -> None:
        """Stop recording and transcribe."""
        if self.live_thread:
            self.recording_status.setText("Stopping and transcribing...")
            self.record_btn.setEnabled(False)
            play_stop_recording()
            self.live_thread.stop_recording()

    def _on_audio_level(self, level: float) -> None:
        """Update audio level meter."""
        # Scale level (0-1) to percentage, with some amplification
        scaled = min(100, int(level * 500))
        self.level_bar.setValue(scaled)

    def _on_live_error(self, error_msg: str) -> None:
        """Handle live transcription error."""
        self.status_label.setText(f"Error: {error_msg}")
        self.recording_status.setText(f"Error: {error_msg}")
        QMessageBox.critical(self, "Error", f"Recording failed:\n{error_msg}")
        logger.error(f"Live transcription error: {error_msg}")

    def _on_live_done(self) -> None:
        """Handle live transcription thread completion."""
        self.record_btn.setText("🎤 Start Recording")
        self.record_btn.setProperty("recording", False)
        self.record_btn.style().unpolish(self.record_btn)
        self.record_btn.style().polish(self.record_btn)
        self.record_btn.setEnabled(True)
        self.recording_status.setText("Ready to record")
        self.level_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.live_thread = None

    def _on_progress(self, message: str) -> None:
        """Handle progress updates."""
        self.status_label.setText(message)
        self.progress_bar.setFormat(message)

    def _on_finished(self, result: dict) -> None:
        """Handle successful transcription."""
        text = result.get("text", "").strip()
        language = result.get("language", "unknown")

        # Apply text transformations
        text = self._apply_text_options(text)

        self.output_text.setPlainText(text)
        self.status_label.setText(f"Done! Detected language: {language} (copied to clipboard)")
        self.progress_bar.setFormat(f"Complete - Language: {language}")
        logger.info(f"Transcription complete, language: {language}")
        play_transcription_complete()

        # Auto-copy to clipboard
        if text:
            QApplication.clipboard().setText(text)
            logger.info("Transcription auto-copied to clipboard")
        
        # Show tray notification if minimized
        if not self.isVisible() or self.isMinimized():
            preview = text[:50] + "..." if len(text) > 50 else text
            self.tray_icon.showMessage(
                "Transcription Complete",
                preview,
                QSystemTrayIcon.MessageIcon.Information,
                3000
            )

    def _apply_text_options(self, text: str) -> str:
        """Apply output options to the transcribed text."""
        if self.lowercase_checkbox.isChecked():
            text = text.lower()
        if self.no_period_checkbox.isChecked() and text.endswith("."):
            text = text[:-1]
        return text

    def _on_error(self, error_msg: str) -> None:
        """Handle transcription error."""
        self.status_label.setText(f"Error: {error_msg}")
        self.progress_bar.setFormat("Error")
        if error_msg != "Cancelled":
            QMessageBox.critical(self, "Error", f"Transcription failed:\n{error_msg}")
        logger.error(f"Transcription error: {error_msg}")

    def _on_thread_done(self) -> None:
        """Handle thread completion (cleanup)."""
        self.transcribe_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.transcription_thread = None

    def _copy_output(self) -> None:
        """Copy transcription to clipboard."""
        text = self.output_text.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.status_label.setText("Copied to clipboard!")
            logger.info("Output copied to clipboard")

    def _save_output(self) -> None:
        """Save transcription to file."""
        text = self.output_text.toPlainText()
        if not text:
            QMessageBox.warning(self, "No Output", "No transcription to save.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Transcription",
            "",
            "Text Files (*.txt);;All Files (*)",
        )
        if file_path:
            Path(file_path).write_text(text, encoding="utf-8")
            self.status_label.setText(f"Saved to {file_path}")
            logger.info(f"Output saved to: {file_path}")

    def _preload_current_model(self) -> None:
        """Preload the currently selected model in the background."""
        model_name = self.model_combo.currentData()
        device = self.device_combo.currentData()

        # Skip if already loaded or loading
        if self._cached_model_name == model_name and self._cached_model_device == device:
            return

        # Cancel any ongoing load
        if self._model_loader_thread and self._model_loader_thread.isRunning():
            self._model_loader_thread.quit()
            self._model_loader_thread.wait(1000)

        self._cached_model = None
        self._cached_model_name = None
        self._cached_model_device = None

        self.status_label.setText(f"Loading model '{model_name}'...")
        self.progress_bar.setMaximum(0)  # Indeterminate

        self._model_loader_thread = ModelLoaderThread(model_name, device, parent=self)
        self._model_loader_thread.progress.connect(self._on_model_load_progress)
        self._model_loader_thread.finished.connect(self._on_model_loaded)
        self._model_loader_thread.error.connect(self._on_model_load_error)
        self._model_loader_thread.start()

    def _on_model_load_progress(self, message: str) -> None:
        """Handle model loading progress."""
        self.status_label.setText(message)

    def _on_model_loaded(self, model: Any, model_name: str, device: str) -> None:
        """Handle model loaded successfully."""
        self._cached_model = model
        self._cached_model_name = model_name
        self._cached_model_device = device
        self.status_label.setText(f"Model '{model_name}' ready")
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat(f"Model '{model_name}' loaded")
        logger.info(f"Model '{model_name}' cached and ready")

    def _on_model_load_error(self, error_msg: str) -> None:
        """Handle model loading error."""
        self.status_label.setText(f"Failed to load model: {error_msg}")
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Model load failed")
        logger.error(f"Model preload failed: {error_msg}")

    def get_cached_model(self) -> Any | None:
        """Get the cached model if it matches current settings."""
        model_name = self.model_combo.currentData()
        device = self.device_combo.currentData()
        if self._cached_model_name == model_name and self._cached_model_device == device:
            return self._cached_model
        return None

    def changeEvent(self, event) -> None:
        """Handle window state changes."""
        super().changeEvent(event)
        # Minimize to tray if enabled
        if event.type() == event.Type.WindowStateChange:
            if self.isMinimized() and self.minimize_to_tray_checkbox.isChecked():
                event.ignore()
                self.hide()
                self.tray_icon.showMessage(
                    "Whisper",
                    f"Running in background. Use {self.settings.get_hotkey()} to record.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000
                )

    def closeEvent(self, event: QCloseEvent) -> None:
        """Handle window close."""
        # If minimize to tray is enabled and not force quit, minimize instead
        if self.minimize_to_tray_checkbox.isChecked() and not self._force_quit:
            event.ignore()
            self.hide()
            self.tray_icon.showMessage(
                "Whisper",
                f"Running in background. Use {self.settings.get_hotkey()} to record.",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )
            return

        # Check file transcription
        if self.transcription_thread and self.transcription_thread.isRunning():
            reply = QMessageBox.question(
                self,
                "Transcription in Progress",
                "A transcription is in progress. Cancel and exit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                self.transcription_thread.cancel()
                self.transcription_thread.wait(5000)
                event.accept()
            else:
                event.ignore()
                return

        # Check live recording
        if self.live_thread and self.live_thread.isRunning():
            reply = QMessageBox.question(
                self,
                "Recording in Progress",
                "Recording is in progress. Cancel and exit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                self.live_thread.cancel()
                self.live_thread.wait(5000)
                event.accept()
            else:
                event.ignore()
                return

        # Save settings before exit
        self._save_settings()

        # Stop hotkey manager
        self.hotkey_manager.stop()

        # Stop model loader if running
        if self._model_loader_thread and self._model_loader_thread.isRunning():
            self._model_loader_thread.quit()
            self._model_loader_thread.wait(1000)

        # Hide tray icon
        self.tray_icon.hide()

        event.accept()


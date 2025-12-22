"""Main window for Whisper GUI."""

from pathlib import Path

import torch
from loguru import logger
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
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
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSizePolicy,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import whisper

from .hotkeys import GlobalHotkeyManager
from .sounds import play_start_recording, play_stop_recording, play_transcription_complete
from .microphone import LiveTranscriptionThread
from .utils import get_available_devices, get_input_devices
from .worker import TranscriptionThread

# Model info with approximate sizes
MODEL_INFO = {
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
LANGUAGES = {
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


class ModelLoaderThread(QThread):
    """Thread to load a model in the background."""

    progress = Signal(str)
    finished = Signal(object, str, str)  # model, model_name, device
    error = Signal(str)

    def __init__(self, model_name: str, device: str, parent=None):
        super().__init__(parent)
        self.model_name = model_name
        self.device = device

    def run(self):
        try:
            from .utils import get_local_model_path

            self.progress.emit(f"Loading model '{self.model_name}'...")
            logger.info(f"Preloading model: {self.model_name} on {self.device}")

            local_path = get_local_model_path(self.model_name)
            if local_path:
                model = whisper.load_model(local_path, device=self.device)
            else:
                model = whisper.load_model(self.model_name, device=self.device)

            logger.info(f"Model '{self.model_name}' loaded successfully")
            self.finished.emit(model, self.model_name, self.device)
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.transcription_thread = None
        self.live_thread = None
        self._cached_model = None
        self._cached_model_name = None
        self._cached_model_device = None
        self._model_loader_thread = None
        self._setup_ui()
        self._setup_hotkeys()
        self._preload_current_model()
        logger.info("Whisper GUI initialized")

    def _setup_hotkeys(self):
        """Set up global hotkeys."""
        self.hotkey_manager = GlobalHotkeyManager(self)
        self.hotkey_manager.toggle_recording.connect(self._on_hotkey_toggle_recording)
        self.hotkey_manager.start()

    def _on_hotkey_toggle_recording(self):
        """Handle global hotkey to toggle recording."""
        # Switch to microphone mode if not already
        if not self.mic_radio.isChecked():
            self.mic_radio.setChecked(True)
        
        # Toggle recording
        self._toggle_recording()

    def _setup_ui(self):
        """Set up the user interface."""
        self.setWindowTitle("Whisper - Speech to Text")
        self.setMinimumSize(800, 650)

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
        )  # Default to turbo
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
        )  # Default to English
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

        # Device row - now with actual CPU/GPU names
        device_row = QHBoxLayout()
        device_row.addWidget(QLabel("Device:"))
        self.device_combo = QComboBox()
        devices = get_available_devices()
        for display_name, device_id in devices:
            self.device_combo.addItem(display_name, device_id)
        # GPU is already first if available, so index 0 is the default
        self.device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        device_row.addWidget(self.device_combo)
        settings_layout.addLayout(device_row)

        # Output options row
        options_row = QHBoxLayout()
        self.lowercase_checkbox = QCheckBox("Lowercase output")
        options_row.addWidget(self.lowercase_checkbox)
        self.no_period_checkbox = QCheckBox("Remove trailing period")
        options_row.addWidget(self.no_period_checkbox)
        options_row.addStretch()
        settings_layout.addLayout(options_row)

        # Connect model/device changes to preload
        self.model_combo.currentIndexChanged.connect(self._preload_current_model)
        self.device_combo.currentIndexChanged.connect(self._preload_current_model)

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
        self.output_text.setFont(QFont("Consolas", 10))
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
        output_btn_row.addWidget(save_btn)

        output_layout.addLayout(output_btn_row)

        layout.addWidget(output_group, stretch=1)

    def _on_source_changed(self, checked: bool):
        """Handle audio source radio button change."""
        if self.file_radio.isChecked():
            self.source_stack.setCurrentIndex(0)
            self.file_action_widget.setVisible(True)
        else:
            self.source_stack.setCurrentIndex(1)
            self.file_action_widget.setVisible(False)

    def _browse_file(self):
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

    def _start_transcription(self):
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

    def _cancel_transcription(self):
        """Cancel the ongoing transcription."""
        if self.transcription_thread:
            self.transcription_thread.cancel()
            self.status_label.setText("Cancelling...")
            logger.info("Transcription cancelled by user")

    def _toggle_recording(self):
        """Toggle microphone recording on/off."""
        if self.live_thread and self.live_thread.isRunning():
            self._stop_recording()
        else:
            self._start_recording()

    def _start_recording(self):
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
        self.live_thread.progress.connect(self._on_recording_ready)
        self.live_thread.level.connect(self._on_audio_level)
        self.live_thread.final_transcription.connect(self._on_finished)
        self.live_thread.error.connect(self._on_live_error)
        self.live_thread.finished.connect(self._on_live_done)
        self.live_thread.start()

    def _on_recording_ready(self, message: str):
        """Enable stop button once recording starts."""
        if "Recording" in message:
            self.record_btn.setText("⏹ Stop Recording")
            self.record_btn.setStyleSheet("background-color: #d32f2f; color: white;")
            self.record_btn.setEnabled(True)
            self.recording_status.setText("Recording... Click Stop when done.")
            play_start_recording()  # Audio notification

    def _stop_recording(self):
        """Stop recording and transcribe."""
        if self.live_thread:
            self.recording_status.setText("Stopping and transcribing...")
            self.record_btn.setEnabled(False)
            play_stop_recording()  # Audio notification
            self.live_thread.stop_recording()

    def _on_audio_level(self, level: float):
        """Update audio level meter."""
        # Scale level (0-1) to percentage, with some amplification
        scaled = min(100, int(level * 500))
        self.level_bar.setValue(scaled)

    def _on_live_error(self, error_msg: str):
        """Handle live transcription error."""
        self.status_label.setText(f"Error: {error_msg}")
        self.recording_status.setText(f"Error: {error_msg}")
        QMessageBox.critical(self, "Error", f"Recording failed:\n{error_msg}")
        logger.error(f"Live transcription error: {error_msg}")

    def _on_live_done(self):
        """Handle live transcription thread completion."""
        self.record_btn.setText("🎤 Start Recording")
        self.record_btn.setStyleSheet("")
        self.record_btn.setEnabled(True)
        self.recording_status.setText("Ready to record")
        self.level_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.live_thread = None

    def _on_progress(self, message: str):
        """Handle progress updates."""
        self.status_label.setText(message)
        self.progress_bar.setFormat(message)

    def _on_finished(self, result: dict):
        """Handle successful transcription."""
        text = result.get("text", "").strip()
        language = result.get("language", "unknown")

        # Apply text transformations
        text = self._apply_text_options(text)

        self.output_text.setPlainText(text)
        self.status_label.setText(f"Done! Detected language: {language} (copied to clipboard)")
        self.progress_bar.setFormat(f"Complete - Language: {language}")
        logger.info(f"Transcription complete, language: {language}")
        play_transcription_complete()  # Audio notification

        # Auto-copy to clipboard
        if text:
            QApplication.clipboard().setText(text)
            logger.info("Transcription auto-copied to clipboard")

    def _apply_text_options(self, text: str) -> str:
        """Apply output options to the transcribed text."""
        if self.lowercase_checkbox.isChecked():
            text = text.lower()
        if self.no_period_checkbox.isChecked() and text.endswith("."):
            text = text[:-1]
        return text

    def _on_error(self, error_msg: str):
        """Handle transcription error."""
        self.status_label.setText(f"Error: {error_msg}")
        self.progress_bar.setFormat("Error")
        if error_msg != "Cancelled":
            QMessageBox.critical(self, "Error", f"Transcription failed:\n{error_msg}")
        logger.error(f"Transcription error: {error_msg}")

    def _on_thread_done(self):
        """Handle thread completion (cleanup)."""
        self.transcribe_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.transcription_thread = None

    def _copy_output(self):
        """Copy transcription to clipboard."""
        text = self.output_text.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.status_label.setText("Copied to clipboard!")
            logger.info("Output copied to clipboard")

    def _save_output(self):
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

    def _preload_current_model(self):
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

    def _on_model_load_progress(self, message: str):
        """Handle model loading progress."""
        self.status_label.setText(message)

    def _on_model_loaded(self, model, model_name: str, device: str):
        """Handle model loaded successfully."""
        self._cached_model = model
        self._cached_model_name = model_name
        self._cached_model_device = device
        self.status_label.setText(f"Model '{model_name}' ready")
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat(f"Model '{model_name}' loaded")
        logger.info(f"Model '{model_name}' cached and ready")

    def _on_model_load_error(self, error_msg: str):
        """Handle model loading error."""
        self.status_label.setText(f"Failed to load model: {error_msg}")
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Model load failed")
        logger.error(f"Model preload failed: {error_msg}")

    def get_cached_model(self):
        """Get the cached model if it matches current settings."""
        model_name = self.model_combo.currentData()
        device = self.device_combo.currentData()
        if self._cached_model_name == model_name and self._cached_model_device == device:
            return self._cached_model
        return None

    def closeEvent(self, event):
        """Handle window close."""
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

        # Stop hotkey manager
        self.hotkey_manager.stop()

        # Stop model loader if running
        if self._model_loader_thread and self._model_loader_thread.isRunning():
            self._model_loader_thread.quit()
            self._model_loader_thread.wait(1000)

        event.accept()

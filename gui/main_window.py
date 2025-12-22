"""Main window for Whisper GUI."""

from pathlib import Path

import torch
from loguru import logger
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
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
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import whisper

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


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.transcription_thread = None
        self._setup_ui()
        logger.info("Whisper GUI initialized")

    def _setup_ui(self):
        """Set up the user interface."""
        self.setWindowTitle("Whisper - Speech to Text")
        self.setMinimumSize(800, 600)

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

        # Device row
        device_row = QHBoxLayout()
        device_row.addWidget(QLabel("Device:"))
        self.device_combo = QComboBox()
        if torch.cuda.is_available():
            self.device_combo.addItem("GPU (CUDA)", "cuda")
        self.device_combo.addItem("CPU", "cpu")
        self.device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        device_row.addWidget(self.device_combo)
        device_row.addStretch()
        settings_layout.addLayout(device_row)

        layout.addWidget(settings_group)

        # File selection group
        file_group = QGroupBox("Audio File")
        file_layout = QHBoxLayout(file_group)
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Select an audio file...")
        self.file_path_edit.setReadOnly(True)
        file_layout.addWidget(self.file_path_edit)

        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_file)
        file_layout.addWidget(browse_btn)

        layout.addWidget(file_group)

        # Action buttons
        btn_row = QHBoxLayout()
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
        layout.addLayout(btn_row)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Ready")
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(0)  # Indeterminate mode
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
        """Start the transcription process."""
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

        # Start worker thread
        self.transcription_thread = TranscriptionThread(
            audio_path, model_name, language, task, device, parent=self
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

    def _on_progress(self, message: str):
        """Handle progress updates."""
        self.status_label.setText(message)
        self.progress_bar.setFormat(message)

    def _on_finished(self, result: dict):
        """Handle successful transcription."""
        text = result.get("text", "").strip()
        language = result.get("language", "unknown")

        self.output_text.setPlainText(text)
        self.status_label.setText(f"Done! Detected language: {language}")
        self.progress_bar.setFormat(f"Complete - Language: {language}")
        logger.info(f"Transcription complete, language: {language}")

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
            from PySide6.QtWidgets import QApplication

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

    def closeEvent(self, event):
        """Handle window close."""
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
        else:
            event.accept()

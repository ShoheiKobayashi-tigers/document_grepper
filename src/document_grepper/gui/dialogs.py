from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from document_grepper.application import (
    MSG,
    current_settings_view,
    exclusion_text_for,
    index_info,
    run_save_individual_exclusions,
    run_save_settings,
)
from document_grepper.csv_export import COLUMNS, FORMAT_FILE, FORMAT_HIT, FORMAT_KEYWORD, FORMAT_KEYWORD_AGG, CsvOptions
from document_grepper.search import SearchResult


class CreateIndexDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("SCR-002 インデックス作成")
        self.name_edit = QLineEdit()
        self.folder_list = QListWidget()
        self.exclusion_edit = QPlainTextEdit()
        add_btn = QPushButton("フォルダ追加")
        add_btn.clicked.connect(self._add_folder)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("インデックス名"))
        layout.addWidget(self.name_edit)
        layout.addWidget(QLabel("対象フォルダ"))
        layout.addWidget(self.folder_list)
        layout.addWidget(add_btn)
        layout.addWidget(QLabel("個別除外（1行に1条件。検索キーワードではない）"))
        layout.addWidget(self.exclusion_edit)
        note = QLabel("作成時は、設定の共通除外と、この画面の個別除外を使う。一致したパスは解析しない。")
        note.setObjectName("note")
        layout.addWidget(note)
        share = QLabel(MSG["MSG-008"])
        share.setObjectName("note")
        layout.addWidget(share)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("作成実行")
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _add_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "対象フォルダ")
        if folder:
            self.folder_list.addItem(folder)

    def _accept(self) -> None:
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "入力", "インデックス名を入力してください。")
            return
        if self.folder_list.count() == 0:
            QMessageBox.warning(self, "入力", "対象フォルダを1件以上指定してください。")
            return
        self.accept()

    def values(self) -> tuple[str, list[str], str]:
        folders = [self.folder_list.item(i).text() for i in range(self.folder_list.count())]
        return self.name_edit.text().strip(), folders, self.exclusion_edit.toPlainText()


class ManageIndexDialog(QDialog):
    diff_requested = None

    def __init__(self, index_id: str, parent=None) -> None:
        super().__init__(parent)
        self.index_id = index_id
        self.setWindowTitle("SCR-003 インデックス管理")
        self.action: str | None = None
        info = index_info(index_id)
        layout = QVBoxLayout(self)
        self.table = QTableWidget(5, 2)
        self.table.setHorizontalHeaderLabels(["項目", "値"])
        rows = [
            ("インデックス名", info.name if info else ""),
            ("作成日時", info.created_at if info else ""),
            ("更新日時", info.updated_at if info else ""),
            ("登録件数", str(info.file_count) if info else "0"),
            ("解析失敗件数", str(info.parse_failure_count) if info else "0"),
        ]
        self.table.setRowCount(6)
        rows.append(("除外件数", str(info.exclusion_count) if info else "0"))
        for i, (key, value) in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(key))
            self.table.setItem(i, 1, QTableWidgetItem(value))
        layout.addWidget(self.table)
        layout.addWidget(QLabel("個別除外（1行に1条件）"))
        self.exclusion_edit = QPlainTextEdit(exclusion_text_for(index_id))
        layout.addWidget(self.exclusion_edit)
        note = QLabel("解析失敗件数と除外件数は分けて表示します。除外条件の反映は差分更新または全件再構築で行います。")
        note.setObjectName("note")
        layout.addWidget(note)
        row = QHBoxLayout()
        save_btn = QPushButton("個別除外を保存")
        diff_btn = QPushButton("差分更新")
        rebuild_btn = QPushButton("全件再構築")
        delete_btn = QPushButton("削除")
        close_btn = QPushButton("閉じる")
        save_btn.clicked.connect(self._save)
        diff_btn.clicked.connect(lambda: self._choose("diff"))
        rebuild_btn.clicked.connect(self._rebuild)
        delete_btn.clicked.connect(self._delete)
        close_btn.clicked.connect(self.reject)
        for btn in (save_btn, diff_btn, rebuild_btn, delete_btn, close_btn):
            row.addWidget(btn)
        layout.addLayout(row)

    def _save(self) -> None:
        result = run_save_individual_exclusions(self.index_id, self.exclusion_edit.toPlainText())
        QMessageBox.information(self, "保存", result.message)

    def _choose(self, action: str) -> None:
        self.action = action
        self.accept()

    def _rebuild(self) -> None:
        if QMessageBox.question(self, "確認", MSG["MSG-010"]) == QMessageBox.Yes:
            self._choose("rebuild")

    def _delete(self) -> None:
        if QMessageBox.question(self, "確認", MSG["MSG-009"]) == QMessageBox.Yes:
            self._choose("delete")


class SettingsDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("SCR-004 設定")
        view = current_settings_view()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("共通除外（1行に1条件。全インデックスに使う）"))
        self.exclusion_edit = QPlainTextEdit(view["common_exclusions"])
        layout.addWidget(self.exclusion_edit)
        layout.addWidget(QLabel("追加テキスト拡張子（Excel / Word / 独自バイナリは入れない）"))
        self.ext_edit = QPlainTextEdit(view["text_extensions"])
        layout.addWidget(self.ext_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _save(self) -> None:
        result = run_save_settings(self.exclusion_edit.toPlainText(), self.ext_edit.toPlainText())
        if result.ok:
            QMessageBox.information(self, "保存", result.message)
            self.accept()
        else:
            QMessageBox.warning(self, "保存失敗", result.message)


class CsvDialog(QDialog):
    def __init__(self, result: SearchResult, parent=None) -> None:
        super().__init__(parent)
        self.result = result
        self.setWindowTitle("SCR-005 CSV 出力")
        layout = QFormLayout(self)
        self.format_box = QComboBox()
        self.format_box.addItem("キーワード単位", FORMAT_KEYWORD)
        self.format_box.addItem("ファイル単位", FORMAT_FILE)
        self.format_box.addItem("キーワード別集計", FORMAT_KEYWORD_AGG)
        self.format_box.addItem("ヒット位置単位", FORMAT_HIT)
        self.format_box.setCurrentIndex(3)
        self.format_box.currentIndexChanged.connect(self._reload_columns)
        layout.addRow("形式", self.format_box)
        self.column_list = QListWidget()
        layout.addRow("出力列", self.column_list)
        self.aggregate_box = QComboBox()
        self.aggregate_box.addItem("集約しない", False)
        self.aggregate_box.addItem("同一ファイル・同一位置・同一キーワードを1件にする", True)
        layout.addRow("重複集約", self.aggregate_box)
        self.sort_box = QComboBox()
        layout.addRow("出力順序", self.sort_box)
        self.header_check = QCheckBox("ヘッダーあり")
        self.header_check.setChecked(True)
        layout.addRow("ヘッダー", self.header_check)
        dest_row = QHBoxLayout()
        self.dest_edit = QLineEdit()
        browse = QPushButton("保存先")
        browse.clicked.connect(self._browse)
        dest_row.addWidget(self.dest_edit)
        dest_row.addWidget(browse)
        layout.addRow("保存先", dest_row)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("出力実行")
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        self._reload_columns()

    def _reload_columns(self) -> None:
        format_id = self.format_box.currentData()
        self.column_list.clear()
        for column in COLUMNS[format_id]:
            self.column_list.addItem(column)
            item = self.column_list.item(self.column_list.count() - 1)
            item.setSelected(True)
        self.column_list.setSelectionMode(QListWidget.MultiSelection)
        self.sort_box.clear()
        self.sort_box.addItem("フルパス昇順", "path")
        self.sort_box.addItem("検索キーワード昇順", "keyword")
        if format_id != FORMAT_HIT:
            self.sort_box.addItem("ヒット件数降順", "count")

    def _browse(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "保存先", "result.csv", "CSV (*.csv)")
        if path:
            self.dest_edit.setText(path)

    def _accept(self) -> None:
        if not self.dest_edit.text().strip():
            QMessageBox.warning(self, "入力", "保存先を指定してください。")
            return
        if not self.selected_columns():
            QMessageBox.warning(self, "入力", "出力列を1つ以上選んでください。")
            return
        self.accept()

    def selected_columns(self) -> list[str]:
        return [item.text() for item in self.column_list.selectedItems()]

    def options(self) -> CsvOptions:
        return CsvOptions(
            format_id=self.format_box.currentData(),
            columns=self.selected_columns(),
            aggregate=bool(self.aggregate_box.currentData()),
            sort=self.sort_box.currentData(),
            header=self.header_check.isChecked(),
        )

    def dest(self) -> Path:
        return Path(self.dest_edit.text().strip())
